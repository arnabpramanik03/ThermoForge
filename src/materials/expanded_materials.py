
# ThermoForge Material Database V2.0
# Expanded engineering material catalogue

MATERIAL_CATALOGUE = {

    "Metal": [
        "Aluminium", "Copper", "Silver", "Gold",
        "Stainless Steel", "Titanium", "Brass",
        "Iron", "Nickel", "Zinc", "Lead", "Tin",
        "Magnesium", "Tungsten", "Molybdenum",
        "Chromium", "Cobalt", "Platinum",
        "Palladium", "Bronze", "Cast Iron",
        "Carbon Steel", "Inconel 625",
        "Inconel 718", "Aluminium 6061",
        "Aluminium 7075", "Stainless Steel 304",
        "Stainless Steel 316", "Titanium Grade 2",
        "Ti-6Al-4V"
    ],

    "Ceramic": [
        "Glass", "Alumina", "Zirconia",
        "Silicon Carbide", "Silicon Nitride",
        "Aluminium Nitride", "Boron Nitride",
        "Boron Carbide", "Magnesia", "Silica",
        "Mullite", "Porcelain", "Quartz",
        "Beryllium Oxide", "Titanium Dioxide"
    ],

    "Polymer": [
        "ABS", "PLA", "PET", "PETG", "PVC",
        "HDPE", "LDPE", "Polypropylene",
        "Polycarbonate", "Nylon 6", "Nylon 66",
        "PTFE", "PEEK", "PMMA", "Epoxy Resin",
        "Polyurethane", "Polystyrene",
        "Silicone Rubber", "EVA", "POM"
    ],

    "Semiconductor": [
        "Silicon", "Germanium",
        "Gallium Arsenide", "Gallium Nitride",
        "Indium Phosphide", "Indium Antimonide",
        "Cadmium Telluride", "Zinc Oxide",
        "Gallium Phosphide", "Indium Arsenide"
    ],

    "Composite": [
        "Carbon Fiber Epoxy",
        "Glass Fiber Epoxy",
        "Kevlar Epoxy",
        "Carbon Carbon Composite",
        "Aluminium SiC Composite",
        "Copper Graphite Composite",
        "Glass Fiber Polyester",
        "Carbon Fiber PEEK",
        "Basalt Fiber Epoxy",
        "Wood Plastic Composite"
    ],

    "Insulation": [
        "Aerogel", "Glass Wool", "Rock Wool",
        "Mineral Wool", "Expanded Polystyrene",
        "Extruded Polystyrene",
        "Polyurethane Foam",
        "Polyisocyanurate Foam",
        "Cellulose Insulation", "Cork",
        "Perlite", "Vermiculite",
        "Ceramic Fiber", "Calcium Silicate",
        "Foam Glass"
    ],

    "Liquid": [
        "Water", "Ethylene Glycol",
        "Propylene Glycol", "Methanol",
        "Ethanol", "Acetone", "Glycerol",
        "Mineral Oil", "Silicone Oil",
        "Transformer Oil", "Engine Oil",
        "Kerosene", "Diesel",
        "Liquid Ammonia", "Liquid Nitrogen"
    ],

    "Gas": [
        "Air", "Nitrogen", "Oxygen",
        "Hydrogen", "Helium", "Argon",
        "Carbon Dioxide", "Methane",
        "Neon", "Krypton"
    ],

    "Phase Change Material": [
        "Paraffin Wax", "Lauric Acid",
        "Myristic Acid", "Palmitic Acid",
        "Stearic Acid", "Capric Acid",
        "Caprylic Acid", "n-Octadecane",
        "n-Hexadecane", "n-Eicosane",
        "Calcium Chloride Hexahydrate",
        "Sodium Sulfate Decahydrate",
        "Sodium Acetate Trihydrate",
        "Magnesium Chloride Hexahydrate",
        "Polyethylene Glycol 600"
    ],

    "Building Material": [
        "Concrete", "Brick", "Granite",
        "Marble", "Sandstone", "Limestone",
        "Gypsum", "Plywood", "Oak Wood",
        "Pine Wood"
    ]
}


def get_material_catalogue():

    return [
        {
            "name": name,
            "category": category
        }
        for category, names in MATERIAL_CATALOGUE.items()
        for name in names
    ]


if __name__ == "__main__":

    for category, names in MATERIAL_CATALOGUE.items():
        print(f"{category}: {len(names)} materials")

    print("-" * 40)
    print(
        f"Total materials: "
        f"{len(get_material_catalogue())}"
    )
