PICK.update({'stone':330,'raft':0})      # 뗏목은 1섬에서 타고 온 것이라 눈 없는 그림 그대로
GROUND.update({k:f'w6g_{k}_{s}' for k,s in dict(grass=450,flower=450,forest=450,path=600,sand=450,rock=600,water=600,ice=450).items()})
DRIFT.update({'big_snowdrift_1':'w6o_big_snowdrift_200','big_snowdrift_2':'w6o_big_snowdrift_300','snowdrift_1':'w6o_snowdrift_300','snowdrift_2':'w6o_snowdrift_b_300','floe_1':'w6o_floe_2_350','floe_2':'w6o_floe_3_350'})
GROUND['path']='w7g_path_550'
PICK.update({'marble_pit_1':330})      # 하얀 산은 눈이 적은 쪽이 바위 면이 또렷함
