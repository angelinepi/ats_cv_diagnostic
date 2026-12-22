# Entirely fictional CV used by the tests: invented person and town, example.com e-mail,
# phone number in the French range reserved for fiction (06 39 98 xx xx).

CV = {
    "name": "Alizée Mercator",
    "headline": "Cartographe principale",
    "address": "12, rue des Girouettes, 00000 Brumeville, France",
    "phone": "+33 6 39 98 01 23",
    "email": "alizee.mercator@example.com",
    "summary": (
        "Cartographe forte de quinze ans d'expérience dans le relevé des courants aériens, la navigation "
        "en ballon et l'encadrement d'équipes d'exploration en altitude."
    ),
    "experience": [
        {
            "title": "Cartographe principale",
            "employer": "Institut des Royaumes Nuageux",
            "start": "09/2003",
            "end": "Aujourd'hui",
            "bullets": [
                "Direction d'une équipe de six cartographes sur des relevés de nuages à haute altitude.",
                "Formation des nouvelles recrues à la lecture des vents, à l'orientation et au terrain.",
            ],
        },
        {
            "title": "Aérostière stagiaire",
            "employer": "Compagnie des Ballons de Brumeville",
            "start": "09/1992",
            "end": "06/1997",
            "bullets": [
                "Pilotage de montgolfières lors de la plupart des vols d'observation sur cinq saisons.",
                "Responsable de l'équipage pendant la dernière année de stage.",
            ],
        },
    ],
    "education": [
        {
            "degree": "Diplôme de cartographie céleste",
            "school": "Académie de Brumeville",
            "start": "09/1991",
            "end": "06/1998",
        }
    ],
    "skills": ["Lecture des vents", "Cartographie", "Pilotage de montgolfière", "Encadrement d'équipe"],
    "languages": ["Français (langue maternelle)", "Anglais (courant)"],
    "certifications": ["Brevet de pilote de ballon, Fédération aérostatique de Brumeville"],
}

STANDARD_TITLES = {
    "summary": "Profil",
    "experience": "Expérience professionnelle",
    "education": "Formation",
    "skills": "Compétences",
    "languages": "Langues",
    "certifications": "Certifications",
}

# headings of at most 5 words, so that they still look like section titles
EXOTIC_TITLES = {
    "summary": "Qui suis-je",
    "experience": "Mes voyages",
    "education": "Mes années à l'Académie",
    "skills": "Mes talents",
    "languages": "Les langues que je parle",
    "certifications": "Papiers officiels",
}

# same jobs, dates written in inconsistent and ambiguous formats
MESSY_DATES = [("sept. '03", "maintenant"), ("1992/09", "juin 1997")]
MESSY_EDUCATION_DATES = ("01.09.1991", "1998")

# Font Awesome private-use code points (phone, envelope, map marker) that an icon font renders as pictograms
ICONS = {"phone": "", "email": "", "address": ""}
