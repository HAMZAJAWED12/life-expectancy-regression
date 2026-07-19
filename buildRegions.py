"""
buildRegions.py - one-off helper that generates data/regions.csv.

Reads the unique country names from the WHO life-expectancy dataset and maps
each to its continent/region. Run once:  python buildRegions.py
The notebook (Q3) then loads data/regions.csv and merges it on Country.
Matching is accent-insensitive so names like 'Cote d'Ivoire' line up safely.
"""

import unicodedata                       # to strip accents for safe name matching
import pandas as pd                      # to read the country list and write the CSV

# Path constants (no magic strings scattered in the code)
SOURCE_CSV = "data/Life Expectancy Data.csv"   # raw WHO dataset
OUTPUT_CSV = "data/regions.csv"                 # country -> region lookup we create


# Region mapping keyed by ASCII-normalised country name -> continent label.
# Six regions: Africa, Asia, Europe, North America, South America, Oceania.
# (North America bundles Central America + the Caribbean; transcontinental
#  states such as Turkey, Cyprus and the Caucasus are placed in Asia, Russia in Europe.)
regionByCountry = {
    # ----- Africa (54) -----
    "Algeria": "Africa", "Angola": "Africa", "Benin": "Africa", "Botswana": "Africa",
    "Burkina Faso": "Africa", "Burundi": "Africa", "Cabo Verde": "Africa", "Cameroon": "Africa",
    "Central African Republic": "Africa", "Chad": "Africa", "Comoros": "Africa", "Congo": "Africa",
    "Cote d'Ivoire": "Africa", "Democratic Republic of the Congo": "Africa", "Djibouti": "Africa",
    "Egypt": "Africa", "Equatorial Guinea": "Africa", "Eritrea": "Africa", "Ethiopia": "Africa",
    "Gabon": "Africa", "Gambia": "Africa", "Ghana": "Africa", "Guinea": "Africa",
    "Guinea-Bissau": "Africa", "Kenya": "Africa", "Lesotho": "Africa", "Liberia": "Africa",
    "Libya": "Africa", "Madagascar": "Africa", "Malawi": "Africa", "Mali": "Africa",
    "Mauritania": "Africa", "Mauritius": "Africa", "Morocco": "Africa", "Mozambique": "Africa",
    "Namibia": "Africa", "Niger": "Africa", "Nigeria": "Africa", "Rwanda": "Africa",
    "Sao Tome and Principe": "Africa", "Senegal": "Africa", "Seychelles": "Africa",
    "Sierra Leone": "Africa", "Somalia": "Africa", "South Africa": "Africa", "South Sudan": "Africa",
    "Sudan": "Africa", "Swaziland": "Africa", "Togo": "Africa", "Tunisia": "Africa",
    "Uganda": "Africa", "United Republic of Tanzania": "Africa", "Zambia": "Africa",
    "Zimbabwe": "Africa",

    # ----- Asia (47) -----
    "Afghanistan": "Asia", "Armenia": "Asia", "Azerbaijan": "Asia", "Bahrain": "Asia",
    "Bangladesh": "Asia", "Bhutan": "Asia", "Brunei Darussalam": "Asia", "Cambodia": "Asia",
    "China": "Asia", "Cyprus": "Asia", "Democratic People's Republic of Korea": "Asia",
    "Georgia": "Asia", "India": "Asia", "Indonesia": "Asia", "Iran (Islamic Republic of)": "Asia",
    "Iraq": "Asia", "Israel": "Asia", "Japan": "Asia", "Jordan": "Asia", "Kazakhstan": "Asia",
    "Kuwait": "Asia", "Kyrgyzstan": "Asia", "Lao People's Democratic Republic": "Asia",
    "Lebanon": "Asia", "Malaysia": "Asia", "Maldives": "Asia", "Mongolia": "Asia",
    "Myanmar": "Asia", "Nepal": "Asia", "Oman": "Asia", "Pakistan": "Asia", "Philippines": "Asia",
    "Qatar": "Asia", "Republic of Korea": "Asia", "Saudi Arabia": "Asia", "Singapore": "Asia",
    "Sri Lanka": "Asia", "Syrian Arab Republic": "Asia", "Tajikistan": "Asia", "Thailand": "Asia",
    "Timor-Leste": "Asia", "Turkey": "Asia", "Turkmenistan": "Asia",
    "United Arab Emirates": "Asia", "Uzbekistan": "Asia", "Viet Nam": "Asia", "Yemen": "Asia",

    # ----- Europe (41) -----
    "Albania": "Europe", "Austria": "Europe", "Belarus": "Europe", "Belgium": "Europe",
    "Bosnia and Herzegovina": "Europe", "Bulgaria": "Europe", "Croatia": "Europe",
    "Czechia": "Europe", "Denmark": "Europe", "Estonia": "Europe", "Finland": "Europe",
    "France": "Europe", "Germany": "Europe", "Greece": "Europe", "Hungary": "Europe",
    "Iceland": "Europe", "Ireland": "Europe", "Italy": "Europe", "Latvia": "Europe",
    "Lithuania": "Europe", "Luxembourg": "Europe", "Malta": "Europe", "Monaco": "Europe",
    "Montenegro": "Europe", "Netherlands": "Europe", "Norway": "Europe", "Poland": "Europe",
    "Portugal": "Europe", "Republic of Moldova": "Europe", "Romania": "Europe",
    "Russian Federation": "Europe", "San Marino": "Europe", "Serbia": "Europe",
    "Slovakia": "Europe", "Slovenia": "Europe", "Spain": "Europe", "Sweden": "Europe",
    "Switzerland": "Europe", "The former Yugoslav republic of Macedonia": "Europe",
    "Ukraine": "Europe", "United Kingdom of Great Britain and Northern Ireland": "Europe",

    # ----- North America incl. Central America + Caribbean (23) -----
    "Antigua and Barbuda": "North America", "Bahamas": "North America", "Barbados": "North America",
    "Belize": "North America", "Canada": "North America", "Costa Rica": "North America",
    "Cuba": "North America", "Dominica": "North America", "Dominican Republic": "North America",
    "El Salvador": "North America", "Grenada": "North America", "Guatemala": "North America",
    "Haiti": "North America", "Honduras": "North America", "Jamaica": "North America",
    "Mexico": "North America", "Nicaragua": "North America", "Panama": "North America",
    "Saint Kitts and Nevis": "North America", "Saint Lucia": "North America",
    "Saint Vincent and the Grenadines": "North America", "Trinidad and Tobago": "North America",
    "United States of America": "North America",

    # ----- South America (12) -----
    "Argentina": "South America", "Bolivia (Plurinational State of)": "South America",
    "Brazil": "South America", "Chile": "South America", "Colombia": "South America",
    "Ecuador": "South America", "Guyana": "South America", "Paraguay": "South America",
    "Peru": "South America", "Suriname": "South America", "Uruguay": "South America",
    "Venezuela (Bolivarian Republic of)": "South America",

    # ----- Oceania (16) -----
    "Australia": "Oceania", "Cook Islands": "Oceania", "Fiji": "Oceania", "Kiribati": "Oceania",
    "Marshall Islands": "Oceania", "Micronesia (Federated States of)": "Oceania",
    "Nauru": "Oceania", "New Zealand": "Oceania", "Niue": "Oceania", "Palau": "Oceania",
    "Papua New Guinea": "Oceania", "Samoa": "Oceania", "Solomon Islands": "Oceania",
    "Tonga": "Oceania", "Tuvalu": "Oceania", "Vanuatu": "Oceania",
}


def asciiKey(name):
    """Return an accent-stripped version of a country name for robust matching."""
    # NFKD splits accented chars into base + combining mark; we drop the marks
    normalised = unicodedata.normalize("NFKD", name)
    return "".join(ch for ch in normalised if not unicodedata.combining(ch))


# Build a lookup whose keys are accent-free, so 'Cote'/'Côte' both resolve
regionByAsciiKey = {asciiKey(country): region for country, region in regionByCountry.items()}

# Read the raw dataset and pull the unique country names exactly as stored
rawData = pd.read_csv(SOURCE_CSV)
uniqueCountries = sorted(rawData["Country"].unique())

# Map every country; collect any that are missing so nothing slips through silently
regionRows = []                          # list of (country, region) pairs to write out
unmappedCountries = []                   # countries with no region match (should stay empty)
for country in uniqueCountries:
    region = regionByAsciiKey.get(asciiKey(country))
    if region is None:
        unmappedCountries.append(country)
    else:
        regionRows.append({"Country": country, "Region": region})

# Hard stop if any country was not classified - guarantees a complete lookup
assert not unmappedCountries, f"Unmapped countries: {unmappedCountries}"

# Write the lookup table to CSV (no index column)
regionsFrame = pd.DataFrame(regionRows)
regionsFrame.to_csv(OUTPUT_CSV, index=False)

# Report what we produced
print(f"Wrote {OUTPUT_CSV} with {len(regionsFrame)} countries.")
print(regionsFrame["Region"].value_counts())
