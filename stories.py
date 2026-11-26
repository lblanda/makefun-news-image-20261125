# stories.py — the world news of Wednesday 25 November 2026, as reported
# that day (Reuters, AP, Daily Mirror, BusinessWorld/Reuters, Standard
# Topic, Daily Summary of World). Every line below is baked in at build
# time; the program runs with no network.
#
# All poster copy is UPPER CASE because the 5x7 font covers capitals,
# digits and a little punctuation. Lines are hand-broken to fit their
# columns: lead deck lines fit 41 chars, panel deck lines 38 chars,
# strip lines 80 chars.

MASTHEAD_TITLE = "THE WORLD IN ONE PICTURE"
MASTHEAD_DATE = "WEDNESDAY 25 NOVEMBER 2026"

# Lead story: the Trump administration's tariff proposal, first reported
# on Wednesday 25 November after an eight-month investigation into excess
# manufacturing capacity; levies of up to 20% on China, the EU and 12
# other major trading partners, to take effect next year.
LEAD = {
    "kicker": "TRADE WAR",
    "headline": [
        "US PROPOSES TARIFFS",
        "OF UP TO 20% ON",
        "CHINA, THE EU AND",
        "12 MORE NATIONS",
    ],
    "deck": [
        "After an eight-month probe into excess",
        "factory capacity, the Trump administration",
        "proposes levies taking effect next year.",
    ],
}

# Panel 1: a US jury convicts Huawei of fraud and conspiring to steal
# trade secrets, in the criminal trial centred on its Iran business;
# Beijing accuses Washington of "suppressing" Chinese companies.
PANEL_HUAWEI = {
    "kicker": "COURTS",
    "headline": [
        "HUAWEI CONVICTED",
        "IN US TRADE-SECRETS",
        "TRIAL",
    ],
    "deck": [
        "A US jury finds the Chinese telecoms",
        "giant guilty of fraud and conspiring to",
        "steal trade secrets, in a case centred",
        "on its Iran business. Beijing protests",
    ],
}

# Panel 2: China's Shenzhou-24 docks at the Tiangong station carrying
# Pakistani Air Force pilot Muhammad Zeeshan Ali, the first foreign
# astronaut to fly aboard a Chinese crewed mission.
PANEL_SPACE = {
    "kicker": "SPACE",
    "headline": [
        "SHENZHOU-24 DOCKS",
        "WITH PAKISTAN'S FIRST",
        "ASTRONAUT ABOARD",
    ],
    "deck": [
        "China's Shenzhou-24 docks at Tiangong",
        "station carrying Pakistani pilot",
        "Muhammad Zeeshan Ali, the first",
        "foreign astronaut on a Chinese mission.",
    ],
}

# Panel 3: Houthi forces strike a tower in Riyadh's financial district,
# wounding 11 — the second such attack in a week. The Saudi-led
# coalition condemns the strike and hits Yemen's Hodeidah port.
PANEL_RIYADH = {
    "kicker": "MIDDLE EAST",
    "headline": [
        "HOUTHI STRIKE HITS",
        "RIYADH TOWER AGAIN",
        "11 WOUNDED",
    ],
    "deck": [
        "A tower in Riyadh's financial",
        "district is hit, the second such",
        "attack in a week. The Saudi-led",
        "coalition hits Yemen's Hodeidah port.",
    ],
}

# Panel 4: a vehicle carrying petroleum products overturns and catches
# fire on the Cairo ring road in Imbaba, killing at least 30 people and
# spreading to nearby cars and motorcycles.
PANEL_CAIRO = {
    "kicker": "EGYPT",
    "headline": [
        "AT LEAST 30 KILLED",
        "IN CAIRO TANKER",
        "FIRE",
    ],
    "deck": [
        "A fuel tanker overturns and bursts",
        "into flames on the Cairo ring road,",
        "killing at least 30 people and",
        "spreading to cars and motorcycles.",
    ],
}

# Bottom strip: four more stories from the same day.
# - Jerusalem District Court judges recommend prosecutors drop the most
#   serious of three corruption cases against caretaker PM Netanyahu.
# - Poland says it will soon create a no-fly zone near its Ukraine
#   border after airspace incursions it blamed on Russia.
# - Bangladesh raises the garment workers' minimum wage 36% after
#   weeks of protests.
# - The CIA and the ODNI suffer a cybersecurity breach of some
#   unclassified information.
STRIP_LABEL = "ALSO TODAY"
STRIP_LINES = [
    "NETANYAHU CASE: JUDGES URGE CHARGES DROPPED - POLAND PLANS NO-FLY ZONE",
    "BANGLADESH RAISES GARMENT WAGE 36% - CIA AND ODNI HIT BY CYBER BREACH",
]
