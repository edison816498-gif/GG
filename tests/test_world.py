from endless_front.world import World

def test_ore_is_clustered():
    world = World(seed=41)
    assert len(world.deposits) == 110
    # Deposits are deliberately grouped around five large resource regions.
    centers = [(520,520),(2550,570),(650,1830),(2500,1840),(1600,420)]
    for cx,cy in centers:
        assert sum(1 for d in world.deposits if (d.x-cx)**2+(d.y-cy)**2 < 230**2) >= 15
