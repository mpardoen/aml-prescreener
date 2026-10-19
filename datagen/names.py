"""Name pools, postal areas and fictional institutions.

Person names are common given names and surnames; every combination is a fictional person.
Company, bank and payment-institution names are invented and checked at publication (step 11).
"""

FIRST_F = ["Anna", "Eva", "Maria", "Karin", "Sara", "Lena", "Emma", "Kerstin", "Ingrid", "Malin",
           "Elin", "Linnea", "Sofia", "Hanna", "Ida", "Julia", "Maja", "Ella", "Wilma", "Alva",
           "Astrid", "Ebba", "Frida", "Johanna", "Camilla", "Helena", "Annika", "Birgitta", "Margareta", "Elisabeth",
           "Ulla", "Gunilla", "Agneta", "Monica", "Susanne", "Jenny", "Therese", "Amanda", "Matilda", "Klara",
           "Fatima", "Amina", "Leyla", "Zeynep", "Mariam", "Noor", "Aisha", "Agnieszka", "Katarzyna", "Linh",
           "Mirja", "Aino", "Sanna", "Petra", "Lovisa", "Nora", "Saga", "Tilda", "Vera", "Stina"]
FIRST_M = ["Lars", "Anders", "Johan", "Per", "Erik", "Karl", "Peter", "Jan", "Mikael", "Hans",
           "Thomas", "Daniel", "Fredrik", "Stefan", "Magnus", "Mattias", "Jonas", "Andreas", "Niklas", "Björn",
           "Oskar", "William", "Lucas", "Hugo", "Elias", "Liam", "Noah", "Alexander", "Viktor", "Filip",
           "Olof", "Gustav", "Axel", "Emil", "Isak", "Leo", "Sven", "Bengt", "Göran", "Rolf",
           "Ali", "Mohammed", "Ahmed", "Hassan", "Omar", "Yusuf", "Mehmet", "Piotr", "Tomasz", "Minh",
           "Juha", "Mika", "Kenneth", "Roger", "Patrik", "Tobias", "Rasmus", "Joel", "Albin", "Adam"]
SURNAMES = ["Andersson", "Johansson", "Karlsson", "Nilsson", "Eriksson", "Larsson", "Olsson", "Persson", "Svensson", "Gustafsson",
            "Pettersson", "Jonsson", "Jansson", "Hansson", "Bengtsson", "Jönsson", "Lindberg", "Jakobsson", "Magnusson", "Olofsson",
            "Lindström", "Lindqvist", "Lindgren", "Berg", "Axelsson", "Bergström", "Lundberg", "Lind", "Lundgren", "Lundqvist",
            "Mattsson", "Berglund", "Fredriksson", "Sandberg", "Henriksson", "Forsberg", "Sjöberg", "Wallin", "Engström", "Eklund",
            "Danielsson", "Lundin", "Håkansson", "Björk", "Bergman", "Gunnarsson", "Holm", "Wikström", "Samuelsson", "Isaksson",
            "Fransson", "Bergqvist", "Nyström", "Holmberg", "Arvidsson", "Löfgren", "Söderberg", "Nyberg", "Blomqvist", "Claesson",
            "Ali", "Hassan", "Mohamed", "Ahmed", "Yilmaz", "Kaya", "Nowak", "Kowalski", "Nguyen", "Tran",
            "Korhonen", "Virtanen", "Hussein", "Abdi", "Popescu", "Petrovic", "Jovanovic", "Haddad", "Rahimi", "Karimi"]

# (first three digits of the postal code, weight): coarse areas only (spec step 11).
POSTAL_AREAS = [("112", 3), ("113", 3), ("114", 3), ("116", 3), ("117", 3), ("118", 2), ("120", 3), ("123", 2),
                ("126", 2), ("129", 2), ("136", 2), ("141", 2), ("145", 2), ("163", 2), ("169", 2), ("175", 2),
                ("182", 2), ("191", 2), ("211", 2), ("214", 2), ("217", 2), ("252", 1), ("302", 1), ("352", 1),
                ("392", 1), ("411", 2), ("413", 2), ("415", 2), ("417", 2), ("421", 2), ("431", 1), ("461", 1),
                ("502", 1), ("553", 1), ("582", 1), ("602", 1), ("652", 1), ("702", 1), ("722", 1), ("753", 2),
                ("791", 1), ("802", 1), ("831", 1), ("852", 1), ("903", 1), ("972", 1)]

# Fictional banks for counterparties. All institution and company names are built from invented
# words with q, x, z or w, so they read as made up and are very unlikely to be registered.
BANKS_SE = ["Qvarnex Sparbank", "Zelkora Bank", "Xorvinka Sparbank", "Wexilo Bank", "Zuntaby Bank",
            "Qolmora Sparbank", "Xambeta Bank", "Zirpula Bank"]
BANK_WEIGHTS_SE = [22, 20, 16, 14, 10, 8, 6, 4]
# Foreign institutions, all fictional: (name, country).
BANKS_FOREIGN = {
    "LT_PI": [("Zaxxomo Payments UAB", "LT"), ("Qyntiva Pay UAB", "LT")],
    "BE_PI": [("Wobbelix Payments SA", "BE")],
    "EE_PI": [("Xeltura Pay OÜ", "EE")],
    "remit": [("Quibzor Bank", "PL"), ("Zorfana Bankası", "TR"), ("Wyrkalo Bank", "IQ"),
              ("Xibbora Bank", "SO"), ("Qartuli Pankki", "FI"), ("Zompfeld Bank", "DE"),
              ("Wexxinh Bank", "VN"), ("Xuntaru Bank", "RO"), ("Qvizzel Sparebank", "NO"),
              ("Zebbrup Bank", "DK")],
}

# Invented roots for company names (no Swedish place-name parts); combined with a trade word and "AB".
_PREFIXES = ["Qvarz", "Zelk", "Xorv", "Wexl", "Zunt", "Qolm", "Xamb", "Zirp", "Wobb", "Qynt", "Zaxx", "Xelt",
             "Quib", "Zorf", "Wyrk", "Xibb", "Qart", "Zomp", "Wexx", "Xunt"]
_SUFFIXES = ["ilo", "umba", "ex", "ora", "inka", "afo", "ulix", "emo", "itta", "obo"]
# 200 invented roots; the register check in step 11 is done per root.
COMPANY_ROOTS = [p + s for p in _PREFIXES for s in _SUFFIXES]
TRADES = {  # trade word: line of business for small companies
    "Bygg": "construction", "Måleri": "painting", "El": "electrical installation", "VVS": "plumbing",
    "Städ": "cleaning services", "Konsult": "IT consulting", "Redovisning": "accounting",
    "Transport": "haulage", "Trädgård": "garden services", "Bilverkstad": "car repair",
    "Design": "graphic design", "Fastigheter": "property management", "Import": "wholesale import",
    "Event": "event services", "Båtservice": "boat service", "Catering": "catering",
}
SEASONAL_TRADES = {"Trädgård", "Båtservice", "Event"}

# Sole traders: (trade, cash-intensive?)
SOLE_TRADES = [("restaurant", True), ("hairdresser", True), ("market stall", True), ("kiosk", True),
               ("nail salon", True), ("taxi", True), ("carpenter", False), ("photographer", False),
               ("translator", False), ("web developer", False), ("physiotherapist", False), ("piano teacher", False)]

OCCUPATIONS = ["nurse", "teacher", "software developer", "engineer", "accountant", "sales assistant", "warehouse worker",
               "bus driver", "electrician", "chef", "care assistant", "project manager", "police officer", "doctor",
               "economist", "consultant", "cleaner", "mechanic", "civil servant", "preschool teacher", "carpenter",
               "lawyer", "customer service agent", "researcher", "pharmacist"]

# Merchants: (name pattern, category, typical amount median SEK, weight)
MERCHANT_KINDS = [
    ("{r} Livs", "groceries", 280, 30), ("Matboden {r}", "groceries", 420, 20), ("{r} Supermarket", "groceries", 650, 12),
    ("{r} Pizzeria", "restaurant", 190, 8), ("Café {r}", "restaurant", 85, 8), ("{r} Krog", "restaurant", 520, 4),
    ("{r} Trafik", "transport", 45, 8), ("{r} Drivmedel", "fuel", 620, 6), ("{r} Parkering", "transport", 60, 4),
    ("{r} Apotek", "pharmacy", 180, 5), ("{r} Kläder", "retail", 600, 6), ("{r} Hem & Bygg", "retail", 750, 4),
    ("{r} Elektronik", "retail", 1400, 2), ("{r} Webbhandel", "online", 450, 6), ("{r} Bokhandel", "retail", 260, 2),
    ("{r} Gym", "leisure", 400, 3), ("{r} Bio", "leisure", 160, 2),
]
EVERYDAY_CATEGORIES = {"groceries", "transport", "fuel", "utilities", "pharmacy"}
BILLER_KINDS = [  # autogiro / bankgiro billers: (name pattern, category, monthly amount range)
    ("{r} Energi", "utilities", (400, 1800)), ("{r} Bredband", "utilities", (300, 550)),
    ("{r} Mobil", "utilities", (150, 450)), ("{r} Försäkring", "insurance", (200, 900)),
    ("{r} Bostäder", "rent", (5500, 13000)), ("{r} Kredit", "loan", (1500, 9000)),
]

# PEP roles: each is held by many people in Sweden or abroad (spec step 3); approximate holder counts.
PEP_ROLES = {
    "Member of the Riksdag": 349,
    "Ambassador": 100,
    "Board member of a state-owned enterprise": 300,
    "General or flag officer in the Armed Forces": 60,
    "Member of a national party board": 150,
    "Justice of the Supreme Court or Supreme Administrative Court": 32,
    "Director or board member of an international organisation": 200,
    "Member of the Riksbank General Council": 22,
    "Member of a foreign national parliament": 5000,
}
FAMILY_ROLES = ["spouse or partner of", "child of", "spouse of a child of", "parent of"]
ASSOCIATE_ROLES = ["joint beneficial owner with", "close business associate of"]
# A role that people sometimes declare by mistake: municipal councillors are not PEPs.
MISTAKEN_PEP_ROLE = "Municipal councillor (kommunfullmäktige)"
