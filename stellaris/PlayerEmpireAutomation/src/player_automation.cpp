#include "common.hpp"
#include "game_state.hpp"
#include "galaxy_manager.hpp"
#include "outliner_manager.hpp"
#include "leader_manager.hpp"
#include "ship_designer.hpp"
#include "command_builder.hpp"
#include <algorithm>
#include <cctype>
#include <string>
#include <set>
#include <map>

namespace bridge::automation {
namespace {
constexpr uint32_t kInvalid = 0xFFFFFFFF;
constexpr size_t kScienceShipTarget = 2;
uint64_t g_next_tick = 0;
bool g_logged_entry = false;
bool g_logged_gate = false;
bool Contains(std::string s, std::string needle) {
    std::transform(s.begin(), s.end(), s.begin(), [](unsigned char c){ return (char)std::tolower(c); });
    std::transform(needle.begin(), needle.end(), needle.begin(), [](unsigned char c){ return (char)std::tolower(c); });
    return s.find(needle) != std::string::npos;
}
bool Idle(const nlohmann::json& f) {
    // OrdersText is localized by the running game; recognize common English and Korean idle labels.
    const auto s = f.value("status", "");
    return s.empty() || Contains(s, "idle") || Contains(s, "no orders") ||
           Contains(s, "nothing") || Contains(s, "대기") ||
           Contains(s, "명령 없음") || Contains(s, "정지") || Contains(s, "유휴");
}
void StaffScientists(const nlohmann::json& science) {
    const auto leaders = LeaderManager::Get().GetLeadersJson();
    if (!leaders.is_object()) return;
    const auto hired = leaders.value("hired_leaders", nlohmann::json::array());
    const auto pool = leaders.value("pool_candidates", nlohmann::json::array());
    bool hire_requested = false;
    for (const auto& f : science) {
        if (!f.is_object() || f.contains("leader_name")) continue;
        const auto fid = f.value("fleet_id", kInvalid);
        if (fid == kInvalid) continue;
        bool assigned = false;
        for (const auto& l : hired) {
            if (!l.is_object() || !Contains(l.value("class", ""), "scientist")) continue;
            if (l.value("assignment_type", "") == "unassigned" && !l.value("is_councilor", false)) {
                auto result = LeaderManager::Get().AssignLeader(l.value("id", kInvalid), "ship", fid);
                LOGF("[PEA] Scientist replacement assign leader=%u ship=%u success=%d.",
                     l.value("id", kInvalid), fid, result.value("success", false) ? 1 : 0);
                if (result.value("success", false)) { assigned = true; break; }
            }
        }
        if (assigned || hire_requested) continue;
        for (const auto& candidate : pool) {
            if (!candidate.is_object() || !Contains(candidate.value("class", ""), "scientist")) continue;
            const auto id = candidate.value("id", kInvalid);
            if (id == kInvalid) continue;
            auto result = LeaderManager::Get().HireLeader(id);
            LOGF("[PEA] Scientist replacement hire candidate=%u success=%d.",
                 id, result.value("success", false) ? 1 : 0);
            hire_requested = result.value("success", false);
            break;
        }
    }
}
void FillCouncilVacancies() {
    const auto leaders = LeaderManager::Get().GetLeadersJson();
    if (!leaders.is_object()) return;
    const auto hired = leaders.value("hired_leaders", nlohmann::json::array());
    std::set<uint32_t> occupied;
    for (const auto& l : hired) {
        if (!l.is_object()) continue;
        const auto seat = l.value("council_position_id", kInvalid);
        if (seat != kInvalid) occupied.insert(seat);
    }
    // Ask the game's own CAssignLeaderCommand::IsValid which council seats
    // each leader can legally occupy. A seat is filled only when no leader
    // currently references its council_position_id.
    for (const auto& l : hired) {
        if (!l.is_object()) continue;
        const auto leader_id = l.value("id", kInvalid);
        if (leader_id == kInvalid) continue;
        const auto assignments = LeaderManager::Get().GetAssignmentsJson(leader_id);
        if (!assignments.is_object()) continue;
        const auto seats = assignments.value("council", nlohmann::json::array());
        for (const auto& seat : seats) {
            if (!seat.is_object() || !seat.value("can_assign", false)) continue;
            const auto seat_id = seat.value("target_id", kInvalid);
            if (seat_id == kInvalid || occupied.count(seat_id)) continue;
            auto result = LeaderManager::Get().AssignLeader(leader_id, "council", seat_id);
            LOGF("[PEA] Council vacancy fill leader=%u seat=%u success=%d.",
                 leader_id, seat_id, result.value("success", false) ? 1 : 0);
            if (result.value("success", false)) occupied.insert(seat_id);
        }
    }
}
void FillGovernorVacancies() {
    const auto leaders = LeaderManager::Get().GetLeadersJson();
    if (!leaders.is_object()) return;
    const auto hired = leaders.value("hired_leaders", nlohmann::json::array());
    const auto pool = leaders.value("pool_candidates", nlohmann::json::array());

    // Build one eligible leader per currently assignable colony. The bridge asks
    // the game's CAssignLeaderCommand::IsValid, so occupied or illegal slots are excluded.
    std::map<uint32_t, uint32_t> vacancy_to_leader;
    bool has_official = false;
    for (const auto& leader : hired) {
        if (!leader.is_object()) continue;
        const auto cls = leader.value("class", "");
        if (!Contains(cls, "official") && !Contains(cls, "governor")) continue;
        has_official = true;
        const auto id = leader.value("id", kInvalid);
        if (id == kInvalid) continue;
        const auto assignments = LeaderManager::Get().GetAssignmentsJson(id);
        if (!assignments.is_object()) continue;
        for (const auto& slot : assignments.value("slots", nlohmann::json::array())) {
            if (!slot.is_object() || slot.value("slot", "") != "governor") continue;
            const auto planet = slot.value("target_id", kInvalid);
            if (planet == kInvalid || vacancy_to_leader.count(planet)) continue;
            vacancy_to_leader.emplace(planet, id);
        }
    }
    for (const auto& vacancy : vacancy_to_leader) {
        auto result = LeaderManager::Get().AssignLeader(vacancy.second, "governor", vacancy.first);
        LOGF("[PEA] Governor vacancy fill leader=%u planet=%u success=%d.",
             vacancy.second, vacancy.first, result.value("success", false) ? 1 : 0);
    }

    // If there is no hired official at all, recruit one from the normal candidate pool.
    // The game's hire command enforces resource cost and leader capacity.
    if (!has_official) {
        for (const auto& candidate : pool) {
            if (!candidate.is_object()) continue;
            const auto cls = candidate.value("class", "");
            if (!Contains(cls, "official") && !Contains(cls, "governor")) continue;
            const auto id = candidate.value("id", kInvalid);
            if (id == kInvalid) continue;
            auto result = LeaderManager::Get().HireLeader(id);
            LOGF("[PEA] Official replacement hire candidate=%u success=%d.",
                 id, result.value("success", false) ? 1 : 0);
            break;
        }
    }
}
void BuildScienceShip(const nlohmann::json& overview, size_t count) {
    if (count >= kScienceShipTarget || !overview.contains("player")) return;
    const auto capital = overview["player"].value("capital_system_id", kInvalid);
    if (capital == kInvalid) return;
    auto options = ShipDesigner::Get().GetBuildableShipsJson({{"system_id", capital}});
    if (!options.value("success", false)) return;
    for (const auto& ship : options.value("buildable", nlohmann::json::array())) {
        if (Contains(ship.value("ship_size", ""), "science")) {
            ShipDesigner::Get().BuildShipJson({{"system_id", capital}, {"design_id", ship.value("design_id", kInvalid)}, {"count", 1}});
            return;
        }
    }
}
void SurveyAndAnomalies(const nlohmann::json& science) {
    for (const auto& f : science) {
        if (!f.is_object()) continue;
        const auto fid = f.value("fleet_id", kInvalid);
        if (fid == kInvalid) continue;
        const auto status = f.value("status", "");
        if (!Idle(f)) {
            LOGF("[PEA] Science ship %u already has orders; status='%s'.", fid, status.c_str());
            continue;
        }
        LOGF("[PEA] Science ship %u is idle; searching survey targets.", fid);
        auto candidates = GalaxyManager::Get().FindSystems("unsurveyed", kInvalid, 30, fid, "");
        const auto systems = candidates.is_object() ? candidates.value("systems", nlohmann::json::array()) : nlohmann::json::array();
        if (!systems.empty()) {
            const auto target = systems.front().value("id", kInvalid);
            auto result = GalaxyManager::Get().Survey(fid, target, kInvalid, false);
            LOGF("[PEA] Survey order ship=%u system=%u success=%d.", fid, target, result.value("success", false) ? 1 : 0);
            continue;
        }
        auto map = GalaxyManager::Get().GetMapJson(kInvalid, 12);
        const auto rows = map.is_object() ? map.value("systems", nlohmann::json::array()) : nlohmann::json::array();
        for (const auto& row : rows) {
            if (row.is_object() && Contains(row.value("flags", ""), "a")) {
                const auto target = row.value("id", kInvalid);
                auto result = GalaxyManager::Get().ResearchAnomalies(fid, target, false);
                LOGF("[PEA] Anomaly order ship=%u system=%u success=%d.", fid, target, result.value("success", false) ? 1 : 0);
                if (result.value("success", false)) break;
            }
        }
    }
}
void ExpandFrontier(const nlohmann::json& construction) {
    for (const auto& f : construction) {
        if (!f.is_object()) continue;
        const auto fid = f.value("fleet_id", kInvalid);
        if (fid == kInvalid) continue;
        const auto status = f.value("status", "");
        if (!Idle(f)) {
            LOGF("[PEA] Construction ship %u already has orders; status='%s'.", fid, status.c_str());
            continue;
        }
        LOGF("[PEA] Construction ship %u is idle; searching outpost targets.", fid);
        auto found = GalaxyManager::Get().FindSystems("outpost", kInvalid, 30, fid, "");
        auto rows = found.is_object() ? found.value("systems", nlohmann::json::array()) : nlohmann::json::array();
        std::stable_sort(rows.begin(), rows.end(), [](const auto& a, const auto& b) {
            if (a.value("borders_own_space", false) != b.value("borders_own_space", false))
                return a.value("borders_own_space", false);
            return a.value("jumps", 999) < b.value("jumps", 999);
        });
        for (const auto& row : rows) {
            if (!row.value("borders_own_space", false) || !row.value("surveyed", false) || !row.value("can_build", false)) continue;
            const auto target = row.value("id", kInvalid);
            auto result = GalaxyManager::Get().BuildOutpost(fid, target, false);
            LOGF("[PEA] Outpost order ship=%u system=%u success=%d.", fid, target, result.value("success", false) ? 1 : 0);
            if (result.value("success", false)) break;
        }
    }
}
}
void Tick() {
    if (!g_logged_entry) {
        LOG("[PEA] Automation Tick is running from the render hook.");
        g_logged_entry = true;
    }
    const auto now = GetTickCount64();
    if (now < g_next_tick) return;
    g_next_tick = now + 2500;
    const auto state = GameState::Get().ReadStatus();
    if (!state.in_game || state.observer || state.is_paused || !CommandBuilder::Get().SdkMatchesExe()) {
        if (!g_logged_gate) {
            LOGF("[PEA] Automation gated: in_game=%d observer=%d paused=%d sdk_match=%d exe_timestamp=%u.",
                 state.in_game ? 1 : 0, state.observer ? 1 : 0, state.is_paused ? 1 : 0,
                 CommandBuilder::Get().SdkMatchesExe() ? 1 : 0, CommandBuilder::Get().ExeTimestamp());
            g_logged_gate = true;
        }
        return;
    }
    g_logged_gate = false;
    const auto overview = GalaxyManager::Get().GetOverviewJson();
    const auto fleets = OutlinerManager::Get().GetCivilianFleetsJson();
    if (!overview.is_object() || !fleets.is_object()) {
        LOGF("[PEA] Automation data unavailable: overview_object=%d fleets_object=%d.",
             overview.is_object() ? 1 : 0, fleets.is_object() ? 1 : 0);
        return;
    }
    const auto science = fleets.value("science_ships", nlohmann::json::array());
    const auto construction = fleets.value("construction_ships", nlohmann::json::array());
    LOGF("[PEA] Tick active: science_ships=%u construction_ships=%u.",
         (unsigned)science.size(), (unsigned)construction.size());
    BuildScienceShip(overview, science.size());
    StaffScientists(science);
    FillCouncilVacancies();
    FillGovernorVacancies();
    SurveyAndAnomalies(science);
    ExpandFrontier(construction);
}
}
