import os
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.styles import getSampleStyleSheet


def generate_mela_pdf():

    # ✅ Base directory (project root)
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

    # ✅ Correct font path
    font_path = os.path.join(BASE_DIR, "static", "fonts", "NotoSansMalayalam.ttf")

    # ✅ Register Malayalam font
    pdfmetrics.registerFont(TTFont("Malayalam", font_path))

    # ✅ Correct PDF output path
    pdf_path = os.path.join(BASE_DIR, "static", "mela_instructions.pdf")

    doc = SimpleDocTemplate(pdf_path, pagesize=A4)

    styles = getSampleStyleSheet()

    # ✅ Apply font
    styles["Title"].fontName = "Malayalam"
    styles["Heading2"].fontName = "Malayalam"
    styles["BodyText"].fontName = "Malayalam"

    # ✅ Better readability
    styles["BodyText"].leading = 18

    content = []

    # -------- Helper functions -------- #
    def title(text):
        content.append(Paragraph(f"<b><font size=18>{text}</font></b>", styles["Title"]))
        content.append(Spacer(1, 14))

    def heading(text):
        content.append(Paragraph(f"<b><font size=14>{text}</font></b>", styles["Heading2"]))
        content.append(Spacer(1, 10))

    def body(text):
        content.append(Paragraph(text, styles["BodyText"]))
        content.append(Spacer(1, 12))

    # -------- Malayalam Content -------- #

    title("ഷീലേൺ മേളയിൽ പങ്കെടുക്കുന്നതിനുള്ള സമ്പൂർണ്ണ മാർഗ്ഗനിർദ്ദേശം")

    heading("സ്വാഗതം")
    body("""
ഷീലേൺ മേളയിൽ പങ്കെടുക്കുന്നതിലേക്ക് ഹൃദയം നിറഞ്ഞ സ്വാഗതം!<br/>
നിങ്ങളുടെ കൈവേലകളും സൃഷ്ടിപരമായ ഉൽപ്പന്നങ്ങളും പ്രദർശിപ്പിക്കാനും വിൽക്കാനും ഇതൊരു മികച്ച അവസരമാണ്.
""")

    heading("പങ്കെടുക്കാനുള്ള ഘട്ടങ്ങൾ")
    body("""
ഘട്ടം 1: ഇവന്റിൽ രജിസ്റ്റർ ചെയ്യുക<br/>
• Events പേജ് തുറക്കുക<br/>
• Register ബട്ടൺ ക്ലിക്ക് ചെയ്യുക<br/>
• പേര്, ഇമെയിൽ, ഫോൺ നമ്പർ നൽകുക<br/><br/>

ഘട്ടം 2: ഉൽപ്പന്നം സമർപ്പിക്കുക<br/>
• Submit Product ക്ലിക്ക് ചെയ്യുക<br/>
• ഉൽപ്പന്നത്തിന്റെ പേര് നൽകുക<br/>
• വിഭാഗം തിരഞ്ഞെടുക്കുക<br/>
• വില നൽകുക<br/>
• ചിത്രം അപ്‌ലോഡ് ചെയ്യുക<br/><br/>

ഘട്ടം 3: അംഗീകാരം ലഭിക്കുക<br/>
• അഡ്മിൻ പരിശോധിക്കും<br/>
• സ്റ്റാറ്റസ് അപ്ഡേറ്റ് ചെയ്യും
""")

    heading("ഉൽപ്പന്ന മാർഗ്ഗനിർദ്ദേശങ്ങൾ")
    body("""
✔ സ്വന്തം നിർമ്മിത ഉൽപ്പന്നങ്ങൾ ആയിരിക്കണം<br/>
✔ വൃത്തിയുള്ളതും നന്നായി പാക്ക് ചെയ്തതുമായിരിക്കണം<br/>
✔ ശരിയായ വിഭാഗത്തിൽ ചേർക്കുക<br/><br/>

ഒഴിവാക്കുക:<br/>
• കേടായ ഉൽപ്പന്നങ്ങൾ<br/>
• ബ്രാൻഡ് കോപ്പികൾ<br/>
• അപകടകാരിയായ വസ്തുക്കൾ
""")

    heading("വില നിശ്ചയം")
    body("""
• വില വ്യക്തമായി കാണിക്കുക<br/>
• മറഞ്ഞ ചിലവുകൾ ഒഴിവാക്കുക<br/>
• യുക്തമായ വില നൽകുക<br/>
• ചെറിയ നാണയങ്ങൾ തയ്യാറാക്കുക
""")

    heading("ഇവന്റ് ദിവസത്തിൽ")
    body("""
• 1 മണിക്കൂർ മുമ്പ് എത്തുക<br/>
• സ്റ്റാൾ തയ്യാറാക്കുക<br/>
• ഉൽപ്പന്നങ്ങൾ നന്നായി പ്രദർശിപ്പിക്കുക<br/>
• ഉപഭോക്താക്കളോട് സൗഹൃദപരമായി പെരുമാറുക
""")

    heading("പ്രമോഷൻ ടിപ്പുകൾ")
    body("""
• സ്റ്റാൾ ആകർഷകമായി അലങ്കരിക്കുക<br/>
• ആത്മവിശ്വാസത്തോടെ സംസാരിക്കുക<br/>
• visiting cards തയ്യാറാക്കുക<br/>
• discount / combo offers നൽകാം
""")

    heading("പ്രധാന നിയമങ്ങൾ")
    body("""
• സംഘാടകരുടെ നിർദ്ദേശങ്ങൾ പാലിക്കുക<br/>
• ശുചിത്വം പാലിക്കുക<br/>
• മറ്റു പങ്കാളികളെ മാനിക്കുക<br/>
• ശബ്ദ മലിനീകരണം ഒഴിവാക്കുക
""")

    heading("പ്രയോജനങ്ങൾ")
    body("""
• ഉൽപ്പന്നങ്ങൾ വിൽക്കാം<br/>
• പുതിയ ഉപഭോക്താക്കളെ നേടാം<br/>
• സ്വന്തം ബ്രാൻഡ് വികസിപ്പിക്കാം<br/>
• നെറ്റ്‌വർക്കിംഗ് അവസരങ്ങൾ ലഭിക്കും
""")

    heading("ബന്ധപ്പെടാൻ")
    body("""
Email: support@shelearn.com<br/>
Phone: +91 98765 43210
""")

    # -------- Build PDF -------- #
    doc.build(content)


# ✅ Run manually
if __name__ == "__main__":
    generate_mela_pdf()