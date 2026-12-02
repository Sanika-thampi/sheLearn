# nlp_data.py

# -------- skill portion --------

DOUBT_PATTERNS = {

    "tailoring": {
        "thread": {
            "keywords": [
                "നൂൽ", "നൂല്", "thread",
                "നൂൽ ഇടുക", "നൂൽ ഇടുന്നത് എങ്ങനെ",
                "thread ഇടുന്നത്", "thread എങ്ങനെ ഇടാം",
                "മെഷീനിൽ നൂൽ ഇടുക", "നൂൽ കയറ്റുക",
                "നൂൽ എങ്ങനെ കയറ്റാം",
                "എങ്ങനെ നൂൽ ഇടാം", "thread setting"
            ],
            "answer": {
                "ml": """നല്ല ചോദ്യം!

തയ്യൽ മെഷീനിൽ നൂൽ ഇടുന്ന വിധം:

1. നൂൽ സ്പൂൾ മുകളിൽ വെക്കുക  
2. ഗൈഡ് വഴി കടത്തുക  
3. ടെൻഷൻ ഡിസ്ക് വഴി താഴേക്ക് കൊണ്ടുവരുക  
4. ടേക്ക്-അപ്പ് ലീവർ വഴി കടത്തുക  
5. സൂചിയിൽ കയറ്റുക  

ശ്രദ്ധിക്കുക:
- ടെൻഷൻ ശരിയാണോ പരിശോധിക്കുക  
- തെറ്റായി ഇടുകയാണെങ്കിൽ stitching ശരിയാകില്ല""",

                "en": """Good question!

How to thread a sewing machine:

1. Place the spool on top  
2. Pass the thread through the guide  
3. Bring it down through the tension disc  
4. Pull it up via the take-up lever  
5. Thread the needle  

Note:
- Check if tension is correct  
- Incorrect threading will ruin stitching"""
            }
        },

        "needle": {
            "keywords": ["സൂചി", "needle", "needle change"],
            "answer": {
                "ml": """സൂചി ഇടുന്ന വിധം:

1. പഴയ സൂചി നീക്കം ചെയ്യുക  
2. flat ഭാഗം പിന്നിലേക്ക് വയ്ക്കുക  
3. holder-ൽ കയറ്റി screw കെട്ടുക  

ശ്രദ്ധിക്കുക:
- വളഞ്ഞ സൂചി ഉപയോഗിക്കരുത്""",

                "en": """How to insert a needle:

1. Remove the old needle  
2. Align flat side to the back  
3. Insert into holder and tighten screw  

Note:
- Do not use a bent needle"""
            }
        }
    },

    "resin": {
        "bubble": {
            "keywords": ["bubble", "ബബിൾ", "കുമിള", "resin bubble"],
            "answer": {
                "ml": """റെസിനിൽ ബബിൾ ഒഴിവാക്കാൻ:

1. മൃദുവായി കലർക്കുക  
2. ഹീറ്റ് ഗൺ ഉപയോഗിക്കുക  
3. ടൂത്ത്‌പിക്ക് ഉപയോഗിച്ച് ബബിൾ നീക്കം ചെയ്യുക  

ശ്രദ്ധിക്കുക:
- അധിക ചൂട് കൊടുക്കരുത്""",

                "en": """To remove bubbles in resin:

1. Mix slowly  
2. Use a heat gun  
3. Remove bubbles with a toothpick  

Note:
- Avoid excessive heat"""
            }
        }
    },

    "crochet": {
        "hook": {
            "keywords": ["hook", "yarn", "pattern", "tension", "crochet"],
            "answer": {
                "en": """To start crochet:

1. Choose correct hook size  
2. Start pattern with yarn  

Note:
- Keep tension consistent"""
            }
        }
    }
}


# ==========================
# PRODUCT DOUBTS
# ==========================

PRODUCT_DOUBTS = {

    "ക്രോശെ കീചെയിൻ": {
        "hook": {
            "keywords": ["hook", "സൂചി", "hook size", "ഏത് hook", "hook എത്ര നമ്പർ"],
            "answer": {
                "ml": """നല്ല ചോദ്യം!

കീചെയിൻ നിർമ്മിക്കാൻ:

1. 2mm - 3mm hook ഉപയോഗിക്കുക  
2. ചെറിയ hook ഉപയോഗിച്ചാൽ shape നന്നാകും  

ശ്രദ്ധിക്കുക:
- വലിയ hook ഉപയോഗിച്ചാൽ loose ആകാം""",

                "en": """Good question!

For making a keychain:

1. Use 2mm - 3mm hook  
2. Small hook gives better shape  

Note:
- Large hooks make it loose"""
            }
        },

        "yarn": {
            "keywords": ["നൂൽ", "yarn", "ഏത് നൂൽ", "keychain yarn"],
            "answer": {
                "ml": """ശരി, ഞാൻ സഹായിക്കാം!

കീചെയിനിന്:

1. cotton yarn ഉപയോഗിക്കുക  
2. durable ആയിരിക്കും  

ശ്രദ്ധിക്കുക:
- soft yarn shape പിടിക്കില്ല""",

                "en": """Sure, I can help!

For keychain:

1. Use cotton yarn  
2. It will be durable  

Note:
- Soft yarn will not hold shape"""
            }
        }
    },

    "ഹാൻഡ് ബാഗ്": {
        "cloth": {
            "keywords": ["തുണി", "cloth", "bag material", "ഏത് തുണി"],
            "answer": {
                "ml": """bag നിർമാണത്തിന്:

1. canvas അല്ലെങ്കിൽ denim ഉപയോഗിക്കുക  
2. thick material തിരഞ്ഞെടുക്കുക  

ശ്രദ്ധിക്കുക:
- thin cloth ഒഴിവാക്കുക""",

                "en": """For making a bag:

1. Select strong fabrics like canvas or denim  
2. Make sure the material is thick and durable  
3. Check if the fabric can hold shape properly  
4. Prefer fabrics that are easy to stitch and long-lasting  

Note:
- Avoid thin or soft cloth, as it may tear easily and won’t maintain the bag’s structure"""
            }
        }
    },

    "റെസിന് ക്ലോക്ക്": {
        "bubble": {
            "keywords": ["ബബിൾ", "bubble", "കുമിള", "resin bubble"],
            "answer": {
                "ml": """റെസിനിൽ bubble:

1. മൃദുവായി കലർക്കുക  
2. ഹീറ്റ് ഗൺ ഉപയോഗിക്കുക  
3. ടൂത്ത്‌പിക്ക് ഉപയോഗിച്ച് നീക്കം ചെയ്യുക  

ശ്രദ്ധിക്കുക:
- അധിക ചൂട് കൊടുക്കരുത്""",

                "en": """In resin:

1. Mix slowly  
2. Use a heat gun  
3. Remove bubbles carefully  

Note:
- Avoid excessive heat"""
            }
        }
    },

    "ക്രോശെ സ്വെറ്റർ": {
        "yarn": {
            "keywords": ["നൂൽ", "yarn", "sweater yarn"],
            "answer": {
                "ml": """ശരി, ഞാൻ സഹായിക്കാം!

സ്വെറ്ററിന്:

1. wool yarn ഉപയോഗിക്കുക  
2. soft material തിരഞ്ഞെടുക്കുക  

ശ്രദ്ധിക്കുക:
- rough yarn ഒഴിവാക്കുക""",

                "en": """Sure, I can help!

For sweater:

1. Use wool yarn  
2. Choose soft material  

Note:
- Avoid rough yarn"""
            }
        }
    }
}