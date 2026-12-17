import pandas as pd
import pvlib
from pvlib.location import Location
import matplotlib.pyplot as plt
from pvlib.location import Location
from pvlib.pvsystem import PVSystem, Array, FixedMount
from pvlib.temperature import TEMPERATURE_MODEL_PARAMETERS

# coordinaten gebouw
latitude=51.09450042377363
longitude=5.7780164890758465

locatie = Location(latitude=latitude, longitude=longitude, tz='Europe/Brussels', altitude=39, name='Maastrichtersteenweg 31 Maaseik')

# voor uw zon, wind gegevens van een jaar (tmy=typical meteorological year):
tmy = pd.read_csv('C:/Users/Tijsd/Documents/Uhasselt_2026_2027/Bachelorproject/Programmeerbest/Project/tmy_ERA5.csv',delimiter=",", skiprows=17, nrows=8760,
                  usecols =["time(UTC)","T2m", "G(h)", "Gb(n)","Gd(h)", "WS10m"], index_col=0)

tmy.index = pd.date_range('2021-01-01 00:00', '2021-12-31 23:00', freq='1h', tz='UTC')
tmy.index = pd.to_datetime(tmy.index, format='%Y%m%d:%H%M', utc=True)


# tmy kolommen hernoemen om data te gebruiken in PVLib:
tmy.columns = ['temp_air', 'ghi', 'dni', 'dhi', 'wind_speed']
tmy.to_csv('tmy_Project.csv')


# Positie van zon voor POA, returnt dus zenith en azimuth van zon
solarpos = pvlib.solarposition.get_solarposition( time= tmy.index, latitude=latitude, longitude=longitude)

# Zelf de hoek en orientatie kiezen voor verschillende berekeningen:
# verschillende aangemaakt, kunnen zo vergelijken
# en instellen van verschillende orientaties van de 6 modulevlakken:
surface_tilt = 10

surface_azimuth_NO = 55
# NO is 2 keer aanwezig
surface_azimuth_ZW1 = 233
surface_azimuth_ZW2 = 235
surface_azimuth_O = 98
surface_azimuth_W = 278


# nu gaan we poa van jaar berekenen met TMY data en zelf dus csv bouwen
# POA staat voor Plane of Array: de instraling op het vlak waarin je zonnepanelen liggen
poa_1 = pvlib.irradiance.get_total_irradiance(
    surface_tilt=surface_tilt,
    surface_azimuth=surface_azimuth_NO,
    solar_zenith=solarpos.apparent_zenith,
    solar_azimuth=solarpos.azimuth,
    dni=tmy["dni"],
    ghi=tmy["ghi"],
    dhi=tmy["dhi"]
)

poa_2 = pvlib.irradiance.get_total_irradiance(
    surface_tilt=surface_tilt,
    surface_azimuth=surface_azimuth_ZW1,
    solar_zenith=solarpos.apparent_zenith,
    solar_azimuth=solarpos.azimuth,
    dni=tmy["dni"],
    ghi=tmy["ghi"],
    dhi=tmy["dhi"]
)

poa_3 = pvlib.irradiance.get_total_irradiance(
    surface_tilt=surface_tilt,
    surface_azimuth=surface_azimuth_ZW2,
    solar_zenith=solarpos.apparent_zenith,
    solar_azimuth=solarpos.azimuth,
    dni=tmy["dni"],
    ghi=tmy["ghi"],
    dhi=tmy["dhi"]
)

poa_4 = pvlib.irradiance.get_total_irradiance(
    surface_tilt=surface_tilt,
    surface_azimuth=surface_azimuth_O,
    solar_zenith=solarpos.apparent_zenith,
    solar_azimuth=solarpos.azimuth,
    dni=tmy["dni"],
    ghi=tmy["ghi"],
    dhi=tmy["dhi"]
)

poa_5 = pvlib.irradiance.get_total_irradiance(
    surface_tilt=surface_tilt,
    surface_azimuth=surface_azimuth_W,
    solar_zenith=solarpos.apparent_zenith,
    solar_azimuth=solarpos.azimuth,
    dni=tmy["dni"],
    ghi=tmy["ghi"],
    dhi=tmy["dhi"]
)

# DataFrame met poa resultaten voor de 5 verschillende azimuths
poa_Project = pd.DataFrame(index=tmy.index)

poa_Project["poa_direct_1"] = poa_1["poa_direct"]
poa_Project["poa_diffuse_1"] = poa_1["poa_sky_diffuse"] + poa_1["poa_ground_diffuse"]
poa_Project["poa_global_1"] = poa_1["poa_global"]

poa_Project["poa_direct_2"] = poa_2["poa_direct"]
poa_Project["poa_diffuse_2"] = poa_2["poa_sky_diffuse"] + poa_2["poa_ground_diffuse"]
poa_Project["poa_global_2"] = poa_2["poa_global"]

poa_Project["poa_direct_3"] = poa_3["poa_direct"]
poa_Project["poa_diffuse_3"] = poa_3["poa_sky_diffuse"] + poa_3["poa_ground_diffuse"]
poa_Project["poa_global_3"] = poa_3["poa_global"]

poa_Project["poa_direct_4"] = poa_4["poa_direct"]
poa_Project["poa_diffuse_4"] = poa_4["poa_sky_diffuse"] + poa_4["poa_ground_diffuse"]
poa_Project["poa_global_4"] = poa_4["poa_global"]

poa_Project["poa_direct_5"] = poa_5["poa_direct"]
poa_Project["poa_diffuse_5"] = poa_5["poa_sky_diffuse"] + poa_5["poa_ground_diffuse"]
poa_Project["poa_global_5"] = poa_5["poa_global"]

# Luchttemp en windsnelheid zijn voor alle situaties hetzelfde, dus gewoon toevoegen
poa_Project["temp_air"] = tmy["temp_air"]
poa_Project["wind_speed"] = tmy["wind_speed"]

# Opslaan als CSV
poa_Project.to_csv('C:/Users/Tijsd/Documents/Uhasselt_2026_2027/Bachelorproject/Programmeerbest/Project/poa_Project.csv')

# Poa data inlezen
start = "2021-01-01 00:00"
end = "2021-12-31 23:00"

poa_Project.index = pd.date_range(start=start, periods= len(poa_Project.index), freq="h")
poa_Project = poa_Project[start:end]

# Datasheet van paneel toevoegen
celltype = 'monoSi'
pdc0 = 485
v_mp = 33.40
i_mp = 14.53
v_oc = 40.40
i_sc = 15.23

# temp characteristieke:
alpha_sc = 0.0005 * i_sc
beta_voc = -0.002 * v_oc
gamma_pdc = -0.26 
cells_in_series = 54
temp_ref = 25

# Celtemperatuur zonnepanelen bepalen per modulevlak
temp_cell1 = pvlib.temperature.faiman(poa_Project["poa_global_1"], poa_Project["temp_air"], poa_Project["wind_speed"])
temp_cell2 = pvlib.temperature.faiman(poa_Project["poa_global_2"], poa_Project["temp_air"], poa_Project["wind_speed"])
temp_cell3 = pvlib.temperature.faiman(poa_Project["poa_global_3"], poa_Project["temp_air"], poa_Project["wind_speed"])
temp_cell4 = pvlib.temperature.faiman(poa_Project["poa_global_4"], poa_Project["temp_air"], poa_Project["wind_speed"])
temp_cell5 = pvlib.temperature.faiman(poa_Project["poa_global_5"], poa_Project["temp_air"], poa_Project["wind_speed"])

# en de effectieve irradiance ook weer 5 keer, door angle of indcidence en incidence angle modifier te berekenen
solarpos = locatie.get_solarposition(times=poa_Project.index)
aoi_1 = pvlib.irradiance.aoi(surface_tilt, surface_azimuth_NO, solarpos.apparent_zenith, solarpos.azimuth)
iam_1 = pvlib.iam.ashrae(aoi_1)
effective_irradiance_1 = poa_Project["poa_direct_1"]*iam_1 + poa_Project['poa_diffuse_1']

aoi_2 = pvlib.irradiance.aoi(surface_tilt, surface_azimuth_ZW1, solarpos.apparent_zenith, solarpos.azimuth)
iam_2 = pvlib.iam.ashrae(aoi_2)
effective_irradiance_2 = poa_Project["poa_direct_2"]*iam_2 + poa_Project['poa_diffuse_2']

aoi_3 = pvlib.irradiance.aoi(surface_tilt, surface_azimuth_ZW2, solarpos.apparent_zenith, solarpos.azimuth)
iam_3 = pvlib.iam.ashrae(aoi_3)
effective_irradiance_3 = poa_Project["poa_direct_3"]*iam_3 + poa_Project['poa_diffuse_3']

aoi_4 = pvlib.irradiance.aoi(surface_tilt, surface_azimuth_O, solarpos.apparent_zenith, solarpos.azimuth)
iam_4 = pvlib.iam.ashrae(aoi_4)
effective_irradiance_4 = poa_Project["poa_direct_4"]*iam_4 + poa_Project['poa_diffuse_4']

aoi_5 = pvlib.irradiance.aoi(surface_tilt, surface_azimuth_W, solarpos.apparent_zenith, solarpos.azimuth)
iam_5 = pvlib.iam.ashrae(aoi_5)
effective_irradiance_5 = poa_Project["poa_direct_5"]*iam_5 + poa_Project['poa_diffuse_5']


# Een cec paneelparameters bepalen met ingegeven datasheet waardes,, single diode model: 
I_L_ref, I_o_ref, R_s, R_sh_ref, a_ref, Adjust = pvlib.ivtools.sdm.fit_cec_sam( celltype = celltype, v_mp = v_mp,
    i_mp = i_mp, v_oc = v_oc, i_sc = i_sc, alpha_sc = alpha_sc,
    beta_voc = beta_voc, gamma_pmp = gamma_pdc , cells_in_series = cells_in_series,
    temp_ref = temp_ref)


# calcparams berkent vijf elektrishce parameters met de gevonde params
cec_parameters_1 = pvlib.pvsystem.calcparams_cec(effective_irradiance_1, temp_cell1, alpha_sc, a_ref, I_L_ref, I_o_ref, R_sh_ref, R_s, Adjust)
cec_parameters_2 = pvlib.pvsystem.calcparams_cec(effective_irradiance_2, temp_cell2, alpha_sc, a_ref, I_L_ref, I_o_ref, R_sh_ref, R_s, Adjust)
cec_parameters_3 = pvlib.pvsystem.calcparams_cec(effective_irradiance_3, temp_cell3, alpha_sc, a_ref, I_L_ref, I_o_ref, R_sh_ref, R_s, Adjust)
cec_parameters_4 = pvlib.pvsystem.calcparams_cec(effective_irradiance_4, temp_cell4, alpha_sc, a_ref, I_L_ref, I_o_ref, R_sh_ref, R_s, Adjust)
cec_parameters_5 = pvlib.pvsystem.calcparams_cec(effective_irradiance_5, temp_cell5, alpha_sc, a_ref, I_L_ref, I_o_ref, R_sh_ref, R_s, Adjust)


# mpp vinden van 1 paneel in elk van de 6 vlakken, we gaan er vanuit dat omvormer constant mpp zoekt en dus het max vermogen benut wordt
# * om te zeggen dat de parameters van cec_paramters_1,2,3,4,5 worden gebruikt als input voor de max_power_point functie
mpp_1 = pvlib.pvsystem.max_power_point(*cec_parameters_1, method='newton')
mpp_2 = pvlib.pvsystem.max_power_point(*cec_parameters_2, method='newton')
mpp_3 = pvlib.pvsystem.max_power_point(*cec_parameters_3, method='newton')
mpp_4 = pvlib.pvsystem.max_power_point(*cec_parameters_4, method='newton')
mpp_5 = pvlib.pvsystem.max_power_point(*cec_parameters_5, method='newton')

# nu toaal DC-vermogen berekenen van een orientatie door * aantal panenlen en dan totaal Dc vermogen van alle 5 orientaties optellen 
# hier wordt het 6de vlak ook mee in rekening gebracht
pdc_NO = mpp_1["p_mp"] * 35
pdc_zw1 = mpp_2["p_mp"] * 16
pdc_zw2 = mpp_3["p_mp"] * 19
pdc_O = mpp_4["p_mp"] * 47
pdc_W = mpp_5["p_mp"] * 39

# Totaal vermogen berkenen
pdc_totaal = pdc_NO + pdc_zw1 + pdc_zw2 + pdc_O + pdc_W

# DC-vermogen omvormer 1: SUN2000-36KTL-M3 
P_DC_omvormer1 = pdc_O + pdc_W

# DC-vermogen omvormer 2: SUN2000-25K-MB0 
P_DC_omvormer2 = pdc_NO + pdc_zw1 + pdc_zw2


# einde DC berekening, nu naar AC met inverter , pdc0 = max ACvermogen
totaal_ac = pvlib.inverter.pvwatts(pdc = P_DC_omvormer1, pdc0 = 36000/0.984,eta_inv_nom = 0.984,eta_inv_ref = 0.9637) + pvlib.inverter.pvwatts(pdc = P_DC_omvormer2, pdc0 = 25000/0.982, eta_inv_nom = 0.982, eta_inv_ref = 0.9637)

Tot_prod_AC = totaal_ac.sum() / 1000

# Nu het verbruik inlezen en vergelijken met de productie van de installatie
verbruik = pd.read_csv('C:/Users/Tijsd/Documents/Uhasselt_2026_2027/Bachelorproject/Programmeerbest/Gegevens_officieel/Totaal_verbruik_gebouw.csv',
                       header=None, names=['verbruik_kWh'], decimal=',', delimiter=';')

verbruik.index = pd.date_range(start='2025-01-01 00:00', periods=len(verbruik), freq='15min')
verbruik_per_uur = verbruik.resample('h').sum()

# Tijdindex van PV-productie gelijkstellen aan verbruiksprofiel
totaal_ac.index = verbruik_per_uur.index

# resultaten dataframe maken met productie en verbruik per uur
resultaten = pd.DataFrame(index=verbruik_per_uur.index)
resultaten['PV_productie_kWh'] = totaal_ac / 1000
resultaten['Verbruik_kWh'] = verbruik_per_uur['verbruik_kWh']

resultaten['Zelfverbruik_kWh'] = resultaten[['PV_productie_kWh', 'Verbruik_kWh']].min(axis=1)
resultaten['Injectie_kWh'] = (resultaten['PV_productie_kWh'] - resultaten['Zelfverbruik_kWh'])
resultaten['Netafname_kWh'] = (resultaten['Verbruik_kWh'] - resultaten['Zelfverbruik_kWh'])


totaal_ac.to_csv('C:/Users/Tijsd/Documents/Uhasselt_2026_2027/Bachelorproject/Programmeerbest/Gegevens_officieel/productie_AC_NieuweInstallatie.csv', sep=';', decimal=',')
resultaten.to_csv('C:/Users/Tijsd/Documents/Uhasselt_2026_2027/Bachelorproject/Programmeerbest/Gegevens_officieel/Resultaten_NieuweInstallatie.csv', sep=';', decimal=',')

zelfconsumptie = (resultaten['Zelfverbruik_kWh'].sum()/ resultaten['PV_productie_kWh'].sum()) * 100
autarkie = (resultaten['Zelfverbruik_kWh'].sum()/ resultaten['Verbruik_kWh'].sum()) * 100


# Resultaten 1 jaar
print("\n--- Resultaten 1 jaar ---")
print("PV-productie:", Tot_prod_AC, "kWh")
print("Gebouwverbruik:", resultaten['Verbruik_kWh'].sum(), "kWh")
print("Zelfverbruik:", resultaten['Zelfverbruik_kWh'].sum(), "kWh")
print("Injectie:", resultaten['Injectie_kWh'].sum(), "kWh")
print("Netafname:", resultaten['Netafname_kWh'].sum(), "kWh")

print("\n--- Verbruiksindicatoren ---")
print("Zelfconsumptiegraad:", zelfconsumptie, "%")
print("Energie-autarkie:", autarkie, "%")

# Gemiddelde PV-productie en verbruik per uur van de dag
gemiddeld_dagprofiel = resultaten.groupby(resultaten.index.hour)[['PV_productie_kWh', 'Verbruik_kWh']].mean()

# Grafiek gemiddeld dagprofiel
gemiddeld_dagprofiel.plot(figsize=(10, 5), marker='o')

plt.title('Gemiddelde PV-productie en gebouwverbruik per uur')
plt.xlabel('Tijd')
plt.ylabel('Energie (kWh)')
plt.xticks(range(0, 24))
plt.grid()
plt.legend(['PV-productie', 'Gebouwverbruik'])
plt.tight_layout()
plt.show()

# Maandelijkse energie berekenen
maandelijks = resultaten[['PV_productie_kWh', 'Verbruik_kWh']].resample('ME').sum()

# Maandnamen instellen
maanden = ['Jan', 'Feb', 'Mrt', 'Apr', 'Mei', 'Jun','Jul', 'Aug', 'Sep', 'Okt', 'Nov', 'Dec']

# Grafiek maken
plt.figure(figsize=(11, 5))

# instellingen voor baren van barplot
breedte = 0.4
x = range(12)

plt.bar([i - breedte/2 for i in x], maandelijks['PV_productie_kWh'], width=breedte, label='PV-productie')

plt.bar([i + breedte/2 for i in x], maandelijks['Verbruik_kWh'], width=breedte, label='Gebouwverbruik')

plt.title('Maandelijkse PV-productie en gebouwverbruik')
plt.xlabel('Maand')
plt.ylabel('Energie (kWh)')
plt.xticks(x, maanden)
plt.grid(axis='y')
plt.legend()
plt.tight_layout()
plt.show()

# Maandelijkse energiebalans
maandbalans = resultaten[['Zelfverbruik_kWh', 'Injectie_kWh', 'Netafname_kWh']].resample('ME').sum()

# Grafiek
plt.figure(figsize=(11, 5))

breedte = 0.25
x = range(12)

plt.bar([i - breedte for i in x], maandbalans['Zelfverbruik_kWh'], width=breedte, label='Zelfverbruik')

plt.bar(x, maandbalans['Injectie_kWh'], width=breedte, label='Injectie')

plt.bar([i + breedte for i in x], maandbalans['Netafname_kWh'], width=breedte, label='Netafname')

plt.title('Maandelijkse energiebalans')
plt.xlabel('Maand')
plt.ylabel('Energie (kWh)')
plt.xticks(x, maanden)
plt.grid(axis='y')
plt.legend()
plt.tight_layout()
plt.show()



# BATTERIJ SIMULATIE

# PV-productie en gebouwverbruik
productie = resultaten['PV_productie_kWh']
verbruik = resultaten['Verbruik_kWh']

# Batterijparameters
capaciteit_max = 20          
capaciteit = 0                   
max_laadvermogen = 10.5 
max_ontlaadvermogen = 10.5 
rendement_laden = 0.96
rendement_ontladen = 0.96

# Grenzen batterij
capaciteit_min = 0
capaciteit_max = capaciteit_max

# Nieuw dataframe voor batterijresultaten
resultaten_batterij = pd.DataFrame(index=resultaten.index)

# Kolommen aanmaken
resultaten_batterij['PV_productie_kWh'] = productie
resultaten_batterij['Verbruik_kWh'] = verbruik
resultaten_batterij['Batterij_SOC'] = 0.0
resultaten_batterij['Batterij_laden'] = 0.0
resultaten_batterij['Batterij_ontladen'] = 0.0
resultaten_batterij['Injectie_met_batterij'] = 0.0
resultaten_batterij['Netafname_met_batterij'] = 0.0

# Batterijsimulatie per uur
for i in range(len(resultaten_batterij)):

    overschot = productie.iloc[i] - verbruik.iloc[i]
    if overschot > 0:
        laden = min(overschot,max_laadvermogen, (capaciteit_max - capaciteit) / rendement_laden)
        capaciteit += laden * rendement_laden
        injectie = overschot - laden
        netafname = 0
        ontladen = 0

    else:
        tekort = abs(overschot)
        ontladen = min(tekort, max_ontlaadvermogen,(capaciteit - capaciteit_min) * rendement_ontladen)
        capaciteit -= ontladen / rendement_ontladen
        netafname = tekort - ontladen
        injectie = 0
        laden = 0

    # Resultaten opslaan in de df
    resultaten_batterij.iloc[i, resultaten_batterij.columns.get_loc('Batterij_SOC')] = capaciteit
    resultaten_batterij.iloc[i, resultaten_batterij.columns.get_loc('Batterij_laden')] = laden
    resultaten_batterij.iloc[i, resultaten_batterij.columns.get_loc('Batterij_ontladen')] = ontladen
    resultaten_batterij.iloc[i, resultaten_batterij.columns.get_loc('Injectie_met_batterij')] = injectie
    resultaten_batterij.iloc[i, resultaten_batterij.columns.get_loc('Netafname_met_batterij')] = netafname

# Resultaten batterij opslaan in nieuwe CSV
resultaten_batterij.to_csv('C:/Users/Tijsd/Documents/Uhasselt_2026_2027/Bachelorproject/Programmeerbest/Gegevens_officieel/Resultaten_nieuweInstallatie_Batterij.csv', sep=';', decimal=',')

# Jaarlijkse resultaten berekenen en printen
print("\n--- Resultaten batterij simulatie 1 jaar ---")
print("Totaal geladen in batterij:", resultaten_batterij['Batterij_laden'].sum(), "kWh")
print("Totaal ontladen uit batterij:", resultaten_batterij['Batterij_ontladen'].sum(), "kWh")
print("Totale injectie:", resultaten_batterij['Injectie_met_batterij'].sum(), "kWh")
print("Totale netafname:", resultaten_batterij['Netafname_met_batterij'].sum(), "kWh")

# TERUGVERDIENTIJD
investering = 10700

prijs_el_afname = 0.22
prijs_el_injectie = 0.045

netafname_z = resultaten['Netafname_kWh'].sum()
injectie_z = resultaten['Injectie_kWh'].sum()

netafname_m = resultaten_batterij['Netafname_met_batterij'].sum()
injectie_m = resultaten_batterij['Injectie_met_batterij'].sum()


besparing_netafname = (netafname_z - netafname_m) * prijs_el_afname
verlies_injectievergoeding = (injectie_z - injectie_m) * prijs_el_injectie
jaarlijkse_besparing = besparing_netafname - verlies_injectievergoeding
terugverdientijd = investering / jaarlijkse_besparing

print("Jaarlijkse besparing:", jaarlijkse_besparing, "euro")
print("Terugverdientijd:", terugverdientijd, "jaar")

# ZELFCONSUMPTIEGRAAD MET BATTERIJ
zelfverbruik_met_batterij = (resultaten_batterij['PV_productie_kWh'].sum() - resultaten_batterij['Injectie_met_batterij'].sum())
zelfconsumptiegraad_met_batterij = (zelfverbruik_met_batterij / resultaten_batterij['PV_productie_kWh'].sum()) * 100

# Autarkiegraad met batterij
autarkiegraad_met_batterij = (zelfverbruik_met_batterij /resultaten_batterij['Verbruik_kWh'].sum()) * 100

# Vergelijking zonder en met batterij
print("\n--- VERGELIJKING ZONDER EN MET BATTERIJ ---")
print("Zelfverbruik zonder batterij:",
      resultaten['Zelfverbruik_kWh'].sum(), "kWh")
print("Zelfverbruik met batterij:",
      zelfverbruik_met_batterij, "kWh")
print("\n")
print("Zelfconsumptiegraad zonder batterij:",
      zelfconsumptie, "%")
print("Zelfconsumptiegraad met batterij:",
      zelfconsumptiegraad_met_batterij, "%")
print("\n")
print("Autarkiegraad zonder batterij:",
      autarkie, "%")
print("Autarkiegraad met batterij:",
      autarkiegraad_met_batterij, "%")


# Maandelijkse netafname zonder en met batterij
netafname_zonder = resultaten['Netafname_kWh'].resample('ME').sum()
netafname_met = resultaten_batterij['Netafname_met_batterij'].resample('ME').sum()


# grafiek om maandelijkse netafname zonder en met batterij te vergelijken
x = range(12)
breedte = 0.4

# Grafiek
plt.figure(figsize=(11, 5))
plt.bar([i - breedte/2 for i in x], netafname_zonder.values, width=breedte, label='Zonder batterij')
plt.bar([i + breedte/2 for i in x], netafname_met.values, width=breedte, label='Met batterij')

plt.title('Maandelijkse netafname voor en na toepassing van batterij')
plt.xlabel('Maand')
plt.ylabel('Netafname (kWh)')
plt.xticks(x, maanden)
plt.grid(axis='y')
plt.legend()
plt.tight_layout()
plt.show()