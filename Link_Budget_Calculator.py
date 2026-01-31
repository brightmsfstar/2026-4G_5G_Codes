import math
import pandas as pd

# -----------------------------
# 3GPP TR 38.901 Path Loss Models
# -----------------------------
def pathloss_umi_nlos(f_mhz, d_m):
    """UMi NLOS Dense Urban pathloss in dB"""
    return 36.7 * math.log10(d_m) + 22.7 + 26 * math.log10(f_mhz / 1000)

def pathloss_uma_nlos(f_mhz, d_m):
    """UMa NLOS Urban pathloss in dB"""
    return 32.4 * math.log10(d_m) + 20 * math.log10(f_mhz) + 20 * math.log10(4*math.pi/3e8)

def pathloss_rma_nlos(f_mhz, d_m):
    """RMa NLOS Rural pathloss in dB (simplified)"""
    return 40 * math.log10(d_m) + 20 * math.log10(f_mhz) + 10

# -----------------------------
# Thermal noise calculation
# -----------------------------
def thermal_noise(bw_hz, nf):
    """Calculate noise floor in dBm"""
    noise_dbm = -174 + 10*math.log10(bw_hz) + nf
    return noise_dbm

# -----------------------------
# MIMO Gain
# -----------------------------
def mimo_gain(mimo_config):
    """Closed loop MIMO gain in dB"""
    gains = {
        "2x2": 3,
        "2x4": 6
    }
    return gains.get(mimo_config.lower(), 0)

# -----------------------------
# Link Budget Calculation
# -----------------------------
def link_budget(distance_m, feeder_loss_db, mimo_config, band_mhz, bandwidth_hz, scenario):
    # Transmitter parameters
    p_tx = 33  # dBm per port
    g_tx = 18  # dBi antenna
    conn_loss = 0.5  # dB
    eirp = p_tx + g_tx - feeder_loss_db - conn_loss
    
    # Receiver parameters
    if mimo_config.lower() == "2x2":
        g_rx = 15
    elif mimo_config.lower() == "2x4":
        g_rx = 18
    else:
        g_rx = 0
    nf = 7  # dB UE noise figure

    # Pathloss
    if scenario.lower() == "dense urban":
        pl = pathloss_umi_nlos(band_mhz, distance_m)
    elif scenario.lower() == "urban":
        pl = pathloss_uma_nlos(band_mhz, distance_m)
    elif scenario.lower() == "rural":
        pl = pathloss_rma_nlos(band_mhz, distance_m)
    else:
        raise ValueError("Invalid scenario")

    # Rx Power
    rx_power = eirp - pl + mimo_gain(mimo_config)
    
    # Noise floor
    noise = thermal_noise(bandwidth_hz, nf)
    
    # SNR
    snr = rx_power - noise
    
    return {
        "Scenario": scenario,
        "Band(MHz)": band_mhz,
        "Bandwidth(Hz)": bandwidth_hz,
        "Distance(m)": distance_m,
        "FeederLoss(dB)": feeder_loss_db,
        "MIMO": mimo_config,
        "PathLoss(dB)": round(pl,2),
        "EIRP(dBm)": round(eirp,2),
        "RxPower(dBm)": round(rx_power,2),
        "NoiseFloor(dBm)": round(noise,2),
        "SNR(dB)": round(snr,2)
    }

# -----------------------------
# Example Usage
# -----------------------------
# Create a table for multiple distances/scenarios
scenarios = ["Dense Urban", "Urban", "Rural"]
distances = [500, 1500, 5000]  # meters
feeder_loss = 1.5
mimo = "2x4"

results = []

for scenario, d in zip(scenarios, distances):
    # 700 MHz, 40 MHz
    results.append(link_budget(d, feeder_loss, mimo, 700, 40e6, scenario))
    # 3700 MHz, 80 MHz
    results.append(link_budget(d, feeder_loss, mimo, 3700, 80e6, scenario))

# Convert to DataFrame
df = pd.DataFrame(results)

# Print table
print(df)

# Save to CSV
df.to_csv("5G_link_budget.csv", index=False)
print("\nLink budget saved to '5G_link_budget.csv'")
