"""Distance budgets in Source units. Do not hide walls, roads, tree crowns
or structural geometry. Collision and shadow baking are independent of fade."""
def budget(name,existing):
    for prefix,limit in (
        ('lx_furn1',1040),('lx_furn0',1250),('lx_furn2',1350),('lx_furn',1420),
        (('a2_desk','jn_desk','jn_bench','jn_pc'),980),
        (('a2_lec','jn_lec'),1100),
        ('gym_ch',1890),('c2_table',1260),
        ('n2_prop_bike',2090),('n2_prop_bin',2160),('n2_prop_bench',2640),
        ('n2_prop_car',3780),('n2_prop_pathpole',3440),
        ('n2_prop_streetpole_',4160)):
        if name.startswith(prefix): return min(existing or limit,limit)
    return existing
