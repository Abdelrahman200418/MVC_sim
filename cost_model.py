import Model_Constants as md_const


def compressor_capital_cost(vapor_mass_flow , eta_m , eta_t , compression_ratio):
    efficiency = eta_m * eta_t
    unit_cost = md_const.compressor_unit_cost
    return unit_cost * vapor_mass_flow * compression_ratio * pow((efficiency/(1-efficiency)) , 0.7)

def evaporator_capital_cost(evaporator_area , material):
    return evaporator_area * md_const.evaporator_unit_cost * md_const.material_factors[material]

def ACC_evaporator(evaporator_area , material ,  interest_rate , life):
    I = evaporator_capital_cost(evaporator_area , material)
    i = interest_rate
    n = life

    return (I * i * pow(1+i , n)) / (pow(1+i , n) - 1)

def ACC_compressor(vapor_mass_flow , eta_m , eta_t , compression_ratio , interest_rate , life):
    I = compressor_capital_cost(vapor_mass_flow , eta_m , eta_t , compression_ratio )
    i = interest_rate
    n = life
    return (I * i * pow(1+i , n)) / (pow(1+i , n) - 1)




