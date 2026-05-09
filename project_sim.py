import numpy as np
import matplotlib.pyplot as plt

Recovery = np.arange(0.001 , 1 , 0.001)

Feed_Temperature = 26 #Degree Celsius
Boiling_Temperature = 100
Salinity = 70 #g/Kg
X_feed = Salinity * 0.001
X_Brine = 0
Feed_flow_rate = 0
Distillate_flow_rate = 0
Brine_flow_rate = 0

compressor_thermal_efficiency = 0.75
compressor_mechanical_efficiency = 0.8
Universal_Gas_Constant = 8.314
Compression_Ratio = 2
adiabatic_exponent = 1.4

#Specifc heat of feed calculation
def feed_cp(t , s): #KJ/Kg
    A = 4206.8 - 6.6197*s + (1.2288 * pow(10 , -2))*pow(s , 2)
    B = -1.1262 + 5.4178*pow(10 , -2)*s - (2.2719 * pow(10 , -4))*pow(s , 2)
    C = 1.2026 * pow(10  , -2) - 5.3566 *pow(10 , -4)*s - (1.8906 * pow(10 , -6))*pow(s , 2)
    D = 6.8777 * pow(10  , -7) + 1.517 *pow(10 , -6)*s - (4.4268 * pow(10 , -9))*pow(s , 2)
    Cp = (A + B*t + C*pow(t , 2) + D*pow(t , 3)) * pow(10 , -3)
    return Cp

def feed_latent_heat(t):
    return 2589.583 + 0.9156 *t - 4.8343 * pow(10 , -2) * pow(t , 2)

def evaporation_sensible_heat(t_b , t_f , s):
    delta_t = t_b - t_f
    delta_t_2 = pow(t_b , 2) - pow(t_f , 2)
    delta_t_3 = pow(t_b , 3) - pow(t_f , 3)
    delta_t_4 = pow(t_b , 4) - pow(t_f , 4)

    A = 4206.8 - 6.6197 * s + (1.2288 * pow(10, -2)) * pow(s, 2)
    B = -1.1262 + 5.4178 * pow(10, -2) * s - (2.2719 * pow(10, -4)) * pow(s, 2)
    C = 1.2026 * pow(10, -2) - 5.3566 * pow(10, -4) * s - (1.8906 * pow(10, -6)) * pow(s, 2)
    D = 6.8777 * pow(10, -7) + 1.517 * pow(10, -6) * s - (4.4268 * pow(10, -9)) * pow(s, 2)
    h = (A*delta_t + B * delta_t_2/2 + C * delta_t_3/3 + D * delta_t_4/4) * pow(10, -3)

    return h

def boiling_point_rise():
    print()

def heat_required_per_kg_feed_for_recovery():
    heat_per_Kg_feed = evaporation_sensible_heat(Boiling_Temperature + 273, Feed_Temperature + 273,
                                                 Salinity) + feed_latent_heat(Boiling_Temperature) * Recovery * (1-X_feed)
    plt.plot(Recovery , heat_per_Kg_feed)
    plt.grid()
    plt.xlabel("Recovery")
    plt.ylabel("Heat Required per Kg of feed (KJ / Kg)")
    plt.title("Heat required per Kg of feed for a certain recovery")
    plt.xticks(np.arange(0 , 1 , 0.05))
    plt.yticks(np.arange(100, 2600, 200))

def heat_required_upon_different_feed_temperatures():
    plt.grid()
    plt.style.use('ggplot')
    t_range = np.arange(26 , 90 , 1)
    r_range = np.arange(0.1 , 1 , 0.2)
    Legends = []
    for r in r_range:
        heat_array = []
        for t in  t_range:
            heat = evaporation_sensible_heat(Boiling_Temperature + 273, t + 273,
                                                 Salinity) + feed_latent_heat(Boiling_Temperature) * r * (1-X_feed)
            heat_array.append(heat)
        plt.plot(t_range, heat_array)


        plt.ylabel("Heat Required (KJ / Kg)")
        plt.xlabel("Feed Temperature (Degree Celsius)")
        Legends.append(f"Recovery = {round(r , 2)}")

    plt.legend(Legends)
    plt.xticks(np.arange(20 , 90 , 5))
    plt.yticks(np.arange(100 , 2600 ,200))
    plt.title("The heat required for a certain recovery \n upon increasing the feed temperature")

def heat_vs_feed_salinity():
    s_range = np.arange(0 , 160 , 1)
    r_range = np.arange(0.1 , 1 , 0.2)
    Legends = []
    for r in r_range:
        heat_array = []
        for s in  s_range:
            heat = evaporation_sensible_heat(Boiling_Temperature + 273, Feed_Temperature + 273,
                                                 s) + feed_latent_heat(Boiling_Temperature) * r * (1-(s * 0.001))
            heat_array.append(heat)
        plt.plot(s_range, heat_array)
        plt.grid()
        plt.ylabel("Heat Required (KJ / Kg)")
        plt.xlabel("Feed Salinity (g/Kg)")
        Legends.append(f"Recovery = {round(r , 2)}")

    plt.legend(Legends)
    plt.xticks(np.arange(0 , 160 , 10))
    plt.yticks(np.arange(100 , 2600 ,200))
    plt.title("The heat required for a certain recovery \n upon increasing the feed salinity")

def overall_heat_transfer_coefficient():
    print("hi")

def area_of_evaporator():
    print('Area')

def compressor_power():
    return (adiabatic_exponent * Universal_Gas_Constant * Boiling_Temperature + 273)*(pow(Compression_Ratio , (adiabatic_exponent -1)/adiabatic_exponent) - 1)/(compressor_thermal_efficiency * compressor_mechanical_efficiency * (adiabatic_exponent - 1))


heat_required_upon_different_feed_temperatures()

plt.show()