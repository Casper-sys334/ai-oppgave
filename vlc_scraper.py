import sqlite3
import urllib.request
import re

# --- KONFIGURASJON ---
DB_NAME = "oppdateringer.db"
PRODUCT_NAME = "VLC Media Player"
# Offisiell URL som inneholder siste versjonsnummer
CHECK_URL = "https://www.videolan.org/vlc/"

def setup_database():
    """Lager databasen og tabellen hvis de ikke finnes."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS produkter (
            navn TEXT PRIMARY KEY,
            versjon TEXT
        )
    ''')
    conn.commit()
    conn.close()

def get_latest_vlc_version():
    """Henter siste versjonsnummer fra VLCs nettside ved hjelp av tekst-søk (Regex)."""
    try:
        headers = {'User-Agent': 'Mozilla/5.0'}
        req = urllib.request.Request(CHECK_URL, headers=headers)
        with urllib.request.urlopen(req) as response:
            html = response.read().decode('utf-8')
            
            # Ser etter tekst som ligner på "vlc-3.0.20" i kildekoden
            match = re.search(r'vlc-(\d+\.\d+\.\d+)', html)
            if match:
                return match.group(1)
    except Exception as e:
        print(f"Kunne ikke koble til nettsiden: {e}")
    return None

def sjekk_for_oppdatering():
    """Sammenligner siste versjon på nett med det som er lagret i SQLite."""
    current_online_version = get_latest_vlc_version()
    
    if not current_online_version:
        print("Feil: Fant ingen versjonsinformasjon på nettet.")
        return

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    # Finn sist lagrede versjon i databasen
    cursor.execute("SELECT versjon FROM produkter WHERE navn = ?", (PRODUCT_NAME,))
    row = cursor.fetchone()

    if row is None:
        # Første gang programmet kjøres for dette produktet
        print(f"Første gangs oppsett: Lagrer versjon {current_online_version} for {PRODUCT_NAME}.")
        cursor.execute("INSERT INTO produkter (navn, versjon) VALUES (?, ?)", (PRODUCT_NAME, current_online_version))
    else:
        last_version = row[0]
        if current_online_version != last_version:
            print(f"*** NY OPPDATERING TILGJENGELIG! ***")
            print(f"Gammel versjon i databasen: {last_version}")
            print(f"Ny versjon tilgjengelig på nett: {current_online_version}")
            # Oppdater databasen til nyeste versjon
            cursor.execute("UPDATE produkter SET versjon = ? WHERE navn = ?", (current_online_version, PRODUCT_NAME))
        else:
            print(f"Du har den nyeste versjonen ({current_online_version}). Ingen oppdatering nødvendig.")

    conn.commit()
    conn.close()

if __name__ == "__main__":
    setup_database()
    print(f"Sjekker etter oppdateringer for {PRODUCT_NAME}...")
    sjekk_for_oppdatering()