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

namespace bridge::automation {
namespace {
constexpr uint32_t kInvalid = 0xFFFFFFFF;
constexpr size_t kScienceShipTarget = 2;
uint64_t g_next_tick = 0;
bool Contains(std::string s, std::string needle) {
    std::transform(s.begin(), s.end(), s.begin(), [](unsigned char c){ return (char)std::tolower(c); });
    std::transform(needle.begin(), needle.end(), needle.begin(), [](unsigned char c){ return (char)std::tolower(c); });
    return s.find(needle) != std::string::npos;
}
bool Idle(const nlohmann::json& f) {
    const auto s = f.value("status", "");
    return s.empty() || Contains(s, "idle") || Contains(s, "no orders");
}
void StaffScientists(const nlohmann::json& science) {
    const auto leaders = LeaderManager::Get().GetLeadersJson();
    if (!leaders.is_object()) return;
    const auto hired = leaders.value("hired_leaders", nlohmann::json::array());
    const auto pool = leaders.value("pool_candidates", nlohmann::json::array());
    for (const auto& f : science) {
        if (!f.is_object() || !Idle(f) || f.contains("leader_name")) continue;
        const auto fid = f.value("fleet_id", kInvalid);
        if (fid == kInvalid) continue;
        bool assigned = false;
        for (const auto& l : hired) {
            if (!l.is_object() || !Contains(l.value("class", ""), "scientist")) continue;
            if (l.value("assignment_type", "") == "unassigned" && !l.value("is_councilor", false)) {
                auto result = LeaderManager::Get().AssignLeader(l.value("id", kInvalid), "ship", fid);
                if (result.value("success", false)) { assigned = true; break; }
            }
        }
        if (assigned) continue;
        for (const auto& c : pool) {
            if (!c.is_object() || !Contains(c.value("class", ""), "scientist")) continue;
            LeaderManager::Get().HireLeader(c.value("id", kInvalid));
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
        if (!f.is_object() || !Idle(f)) continue;
        const auto fid = f.value("fleet_id", kInvalid);
        if (fid == kInvalid) continue;
        auto candidates = GalaxyManager::Get().FindSystems("unsurveyed", kInvalid, 30, fid, "");
        const auto systems = candidates.is_object() ? candidates.value("systems", nlohmann::json::array()) : nlohmann::json::array();
        if (!systems.empty()) {
            GalaxyManager::Get().Survey(fid, systems.front().value("id", kInvalid), kInvalid, false);
            continue;
        }
        auto map = GalaxyManager::Get().GetMapJson(kInvalid, 12);
        const auto rows = map.is_object() ? map.value("systems", nlohmann::json::array()) : nlohmann::json::array();
        for (const auto& row : rows) {
            if (row.is_object() && Contains(row.value("flags", ""), "a")) {
                if (GalaxyManager::Get().ResearchAnomalies(fid, row.value("id", kInvalid), false).value("success", false)) break;
            }
        }
    }
}
void ExpandFrontier(const nlohmann::json& construction) {
    for (const auto& f : construction) {
        if (!f.is_object() || !Idle(f)) continue;
        const auto fid = f.value("fleet_id", kInvalid);
        if (fid == kInvalid) continue;
        auto found = GalaxyManager::Get().FindSystems("outpost", kInvalid, 30, fid, "");
        auto rows = found.is_object() ? found.value("systems", nlohmann::json::array()) : nlohmann::json::array();
        std::stable_sort(rows.begin(), rows.end(), [](const auto& a, const auto& b) {
            if (a.value("borders_own_space", false) != b.value("borders_own_space", false))
                return a.value("borders_own_space", false);
            return a.value("jumps", 999) < b.value("jumps", 999);
        });
        for (const auto& row : rows) {
            if (!row.value("borders_own_space", false) || !row.value("surveyed", false) || !row.value("can_build", false)) continue;
            if (GalaxyManager::Get().BuildOutpost(fid, row.value("id", kInvalid), false).value("success", false)) break;
        }
    }
}
}
void Tick() {
    const auto now = GetTickCount64();
    if (now < g_next_tick) return;
    g_next_tick = now + 2500;
    const auto state = GameState::Get().ReadStatus();
    if (!state.in_game || state.observer || state.is_paused || !CommandBuilder::Get().SdkMatchesExe()) return;
    const auto overview = GalaxyManager::Get().GetOverviewJson();
    const auto fleets = OutlinerManager::Get().GetCivilianFleetsJson();
    if (!overview.is_object() || !fleets.is_object()) return;
    const auto science = fleets.value("science_ships", nlohmann::json::array());
    const auto construction = fleets.value("construction_ships", nlohmann::json::array());
    BuildScienceShip(overview, science.size());
    StaffScientists(science);
    SurveyAndAnomalies(science);
    ExpandFrontier(construction);
}
}
