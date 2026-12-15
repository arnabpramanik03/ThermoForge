
# ThermoForge Engineering Analysis Studio
# Material Properties Database V2.0
# Preliminary engineering reference values
# Independent source verification required

MATERIAL_PROPERTIES = [

    # Name, conductivity, density, specific heat

    ("Iron", 80.2, 7874, 449),
    ("Nickel", 90.9, 8908, 444),
    ("Zinc", 116, 7140, 388),
    ("Lead", 35.3, 11340, 128),
    ("Tin", 66.8, 7310, 227),
    ("Magnesium", 156, 1738, 1023),
    ("Tungsten", 173, 19250, 132),
    ("Molybdenum", 138, 10280, 251),
    ("Chromium", 93.9, 7190, 449),
    ("Cobalt", 100, 8900, 421),
    ("Platinum", 71.6, 21450, 133),
    ("Palladium", 71.8, 12023, 244),

    # Metals and alloys

    ("Bronze", 60, 8800, 380),
    ("Cast Iron", 55, 7200, 460),
    ("Carbon Steel", 50, 7850, 486),
    ("Inconel 625", 9.8, 8440, 410),
    ("Inconel 718", 11.4, 8190, 435),
    ("Aluminium 6061", 167, 2700, 896),
    ("Aluminium 7075", 130, 2810, 960),
    ("Stainless Steel 304", 16.2, 7930, 500),
    ("Stainless Steel 316", 16.3, 8000, 500),
    ("Titanium Grade 2", 16.4, 4510, 523),
    ("Ti-6Al-4V", 6.7, 4430, 526),

    # Ceramics

    ("Zirconia", 2.5, 6050, 480),
    ("Silicon Carbide", 120, 3210, 750),
    ("Silicon Nitride", 30, 3200, 700),
    ("Aluminium Nitride", 170, 3260, 740),
    ("Boron Nitride", 30, 2100, 800),
    ("Boron Carbide", 30, 2520, 950),
    ("Magnesia", 45, 3580, 880),
    ("Silica", 1.4, 2200, 730),
    ("Mullite", 5, 3100, 800),
    ("Porcelain", 1.5, 2400, 900),
    ("Quartz", 7.7, 2650, 730),
    ("Beryllium Oxide", 250, 3010, 1000),
    ("Titanium Dioxide", 8.5, 4230, 690),

    # Polymers and plastics

    ("ABS", 0.18, 1050, 1300),
    ("PLA", 0.13, 1240, 1800),
    ("PET", 0.24, 1380, 1200),
    ("PETG", 0.21, 1270, 1200),
    ("PVC", 0.19, 1400, 900),
    ("HDPE", 0.45, 950, 1900),
    ("LDPE", 0.33, 920, 2300),
    ("Polypropylene", 0.22, 900, 1900),
    ("Polycarbonate", 0.20, 1200, 1200),
    ("Nylon 6", 0.25, 1130, 1700),
    ("Nylon 66", 0.25, 1140, 1670),
    ("PTFE", 0.25, 2200, 1000),
    ("PEEK", 0.25, 1300, 1300),
    ("PMMA", 0.19, 1180, 1470),
    ("Epoxy Resin", 0.20, 1200, 1100),
    ("Polyurethane", 0.25, 1200, 1500),
    ("Polystyrene", 0.13, 1050, 1300),
    ("Silicone Rubber", 0.20, 1100, 1500),
    ("EVA", 0.34, 950, 2100),
    ("POM", 0.31, 1410, 1470),

    # Semiconductors

    ("Germanium", 60, 5323, 320),
    ("Gallium Arsenide", 55, 5317, 330),

    # Remaining semiconductors

    ("Gallium Nitride", 130, 6150, 490),
    ("Indium Phosphide", 68, 4810, 310),
    ("Indium Antimonide", 18, 5775, 200),
    ("Cadmium Telluride", 6.2, 5850, 210),
    ("Zinc Oxide", 50, 5610, 495),
    ("Gallium Phosphide", 110, 4138, 430),
    ("Indium Arsenide", 27, 5667, 250),

    # Composite materials

    ("Carbon Fiber Epoxy", 5, 1600, 900),
    ("Glass Fiber Epoxy", 0.35, 1900, 1000),
    ("Kevlar Epoxy", 0.30, 1400, 1100),
    ("Carbon Carbon Composite", 40, 1800, 710),
    ("Aluminium SiC Composite", 180, 2900, 850),
    ("Copper Graphite Composite", 200, 6500, 500),
    ("Glass Fiber Polyester", 0.35, 1800, 1000),
    ("Carbon Fiber PEEK", 1.0, 1450, 1100),
    ("Basalt Fiber Epoxy", 0.40, 1900, 950),
    ("Wood Plastic Composite", 0.25, 1200, 1500),

    # Thermal insulation

    ("Aerogel", 0.015, 100, 1000),
    ("Glass Wool", 0.040, 24, 840),
    ("Rock Wool", 0.038, 100, 840),
    ("Mineral Wool", 0.040, 80, 840),
    ("Expanded Polystyrene", 0.035, 25, 1300),
    ("Extruded Polystyrene", 0.030, 35, 1450),
    ("Polyurethane Foam", 0.025, 40, 1400),
    ("Polyisocyanurate Foam", 0.023, 35, 1400),
    ("Cellulose Insulation", 0.040, 55, 1400),
    ("Cork", 0.040, 120, 1800),
    ("Perlite", 0.050, 100, 837),
    ("Vermiculite", 0.065, 120, 840),
    ("Ceramic Fiber", 0.060, 128, 1000),
    ("Calcium Silicate", 0.060, 250, 1000),
    ("Foam Glass", 0.045, 120, 840),

    # Liquids and coolants

    ("Ethylene Glycol", 0.252, 1113, 2380),
    ("Propylene Glycol", 0.200, 1036, 2500),
    ("Methanol", 0.203, 792, 2530),
    ("Ethanol", 0.171, 789, 2440),
    ("Acetone", 0.161, 784, 2150),
    ("Glycerol", 0.285, 1260, 2400),
    ("Mineral Oil", 0.130, 850, 1900),
    ("Silicone Oil", 0.150, 960, 1500),
    ("Transformer Oil", 0.130, 880, 1900),
    ("Engine Oil", 0.145, 870, 2000),
    ("Kerosene", 0.145, 800, 2100),
    ("Diesel", 0.130, 830, 2000),
    ("Liquid Ammonia", 0.520, 682, 4700),
    ("Liquid Nitrogen", 0.140, 808, 2040),

    # Gases

    ("Nitrogen", 0.026, 1.145, 1040),
    ("Oxygen", 0.0263, 1.308, 918),
    ("Hydrogen", 0.180, 0.0824, 14300),
    ("Helium", 0.151, 0.164, 5193),
    ("Argon", 0.0177, 1.634, 520),
    ("Carbon Dioxide", 0.0168, 1.798, 846),
    ("Methane", 0.034, 0.656, 2220),
    ("Neon", 0.049, 0.825, 1030),
    ("Krypton", 0.0095, 3.425, 248),

    # Phase change materials

    ("Paraffin Wax", 0.21, 900, 2100),
    ("Lauric Acid", 0.16, 880, 2000),
    ("Myristic Acid", 0.17, 860, 2000),
    ("Palmitic Acid", 0.17, 850, 2100),
    ("Stearic Acid", 0.17, 940, 2000),
    ("Capric Acid", 0.15, 890, 2000),
    ("Caprylic Acid", 0.15, 910, 2000),
    ("n-Octadecane", 0.15, 780, 2200),
    ("n-Hexadecane", 0.15, 770, 2200),
    ("n-Eicosane", 0.20, 790, 2200),
    ("Calcium Chloride Hexahydrate", 0.54, 1710, 1400),
    ("Sodium Sulfate Decahydrate", 0.50, 1460, 1800),
    ("Sodium Acetate Trihydrate", 0.60, 1450, 2000),
    ("Magnesium Chloride Hexahydrate", 0.60, 1560, 1600),
    ("Polyethylene Glycol 600", 0.20, 1120, 2200),

    # Building materials

    ("Concrete", 1.40, 2300, 880),
    ("Brick", 0.72, 1800, 840),
    ("Granite", 2.80, 2700, 790),
    ("Marble", 2.50, 2700, 880),
    ("Sandstone", 1.80, 2200, 920),
    ("Limestone", 1.30, 2300, 900),
    ("Gypsum", 0.48, 950, 1090),
    ("Plywood", 0.13, 600, 1600),
    ("Oak Wood", 0.17, 700, 1700),
    ("Pine Wood", 0.12, 500, 1600),

]


def get_material_properties():

    return [
        {
            "name": name,
            "conductivity": k,
            "density": rho,
            "specific_heat": cp,
            "thermal_diffusivity": k / (rho * cp)
        }
        for name, k, rho, cp in MATERIAL_PROPERTIES
    ]


if __name__ == "__main__":

    print("Material properties loaded successfully.")
    print(f"Additional materials: {len(MATERIAL_PROPERTIES)}")
