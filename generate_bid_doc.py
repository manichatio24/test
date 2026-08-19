#!/usr/bin/env python3
"""Generate Dynotech Solutions GeM bid compliance Word pack.

Source format: sample letter pack (4Arty DYNO1).
Source bid: GEM/2026/B/7735756 – Radio Telephony Simulator
            (16 RAPID Signal Regiment, Sriganganagar).
"""

from pathlib import Path

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
OUTPUT = ROOT / "output" / "Dynotech_GEM_B_7735756_Bid_Compliance.docx"

# Bid / letter constants
REF = "DYN/08/1"
DATE = "18-08-2026"
BID_NO = "GEM/2026/B/7735756"
BID_DATED = "29-07-2026"
TENDER_NAME = "RADIO TELEPHONY SIMULATOR"
FIRM = "Dynotech Solutions"
SIGNATORY = "Ch Swapna"
DESIGNATION = "Proprietor"
PLACE = "Hyderabad"

BUYER_LINES = [
    "The Commanding Officer,",
    "16 RAPID Signal Regiment,",
    "Sadhuwali Cantt,",
    "Sriganganagar,",
    "Rajasthan – 335001",
]

FIRM_ADDRESS = (
    "6-2-97 to 100, Flat No 213, MNK Constructions, "
    "New Bhoiguda, Secunderabad-500 003"
)
FIRM_PHONE = "040-27542225"
FIRM_MOBILE = "9491060686 / 9963504044"
FIRM_EMAIL = "dynotechsol@gmail.com"

BANK = {
    "A/c No": "610201010050160",
    "Name": "Dynotech Solutions",
    "MICR No. of the Branch": "500026011",
    "Type of account (current/saving)": "Current account",
    "NEFT / IFSC Code": "UBIN0541150",
    "Branch Code": "541150",
    "TIN No": "36350527384",
    "PAN No": "ARAPC0373R",
    "GSTIN": "36ARAPC0373R2ZN",
    "Contact Details": "9491060686 / 9963504044",
}


def set_run_font(run, name="Times New Roman", size=12, bold=False, italic=False, color=None):
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    if color is not None:
        run.font.color.rgb = color


def set_paragraph_format(
    p,
    *,
    align=WD_ALIGN_PARAGRAPH.JUSTIFY,
    space_before=0,
    space_after=6,
    line=1.08,
    first_line=0,
    left=0,
):
    pf = p.paragraph_format
    pf.alignment = align
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    pf.line_spacing = line
    pf.first_line_indent = Inches(first_line) if first_line else None
    pf.left_indent = Inches(left) if left else None


def add_text(p, text, **kwargs):
    run = p.add_run(text)
    set_run_font(run, **kwargs)
    return run


def shade_cell(cell, hex_color):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), hex_color)
    shd.set(qn("w:val"), "clear")
    tcPr.append(shd)


def set_cell_border(cell, **kwargs):
    """kwargs: top/left/bottom/right = {'sz': '8', 'val': 'single', 'color': '000000'}"""
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcBorders = tcPr.find(qn("w:tcBorders"))
    if tcBorders is None:
        tcBorders = OxmlElement("w:tcBorders")
        tcPr.append(tcBorders)
    for edge, attrs in kwargs.items():
        element = tcBorders.find(qn(f"w:{edge}"))
        if element is None:
            element = OxmlElement(f"w:{edge}")
            tcBorders.append(element)
        for k, v in attrs.items():
            element.set(qn(f"w:{k}"), str(v))


def set_table_borders(table, sz="8", color="000000"):
    tbl = table._tbl
    tblPr = tbl.tblPr if tbl.tblPr is not None else OxmlElement("w:tblPr")
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), sz)
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), color)
        borders.append(el)
    tblPr.append(borders)


def prevent_row_split(row):
    tr = row._tr
    trPr = tr.get_or_add_trPr()
    cant = OxmlElement("w:cantSplit")
    trPr.append(cant)


def set_keep_together(paragraph):
    pPr = paragraph._p.get_or_add_pPr()
    kt = OxmlElement("w:keepNext")
    pPr.append(kt)


def header_bottom_border(paragraph):
    pPr = paragraph._p.get_or_add_pPr()
    pBdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "12")
    bottom.set(qn("w:space"), "4")
    bottom.set(qn("w:color"), "8B0000")
    pBdr.append(bottom)
    pPr.append(pBdr)


def add_page_break(doc):
    p = doc.add_paragraph()
    set_paragraph_format(p, space_before=0, space_after=0)
    run = p.add_run()
    br = OxmlElement("w:br")
    br.set(qn("w:type"), "page")
    run._r.append(br)


def add_body(doc, text, *, bold=False, size=12, space_after=8, align=WD_ALIGN_PARAGRAPH.JUSTIFY, left=0):
    p = doc.add_paragraph()
    set_paragraph_format(p, align=align, space_after=space_after, left=left)
    add_text(p, text, size=size, bold=bold)
    return p


def add_heading_line(doc, text, *, size=13, space_before=8, space_after=6, underline=False, center=False):
    p = doc.add_paragraph()
    set_paragraph_format(
        p,
        align=WD_ALIGN_PARAGRAPH.CENTER if center else WD_ALIGN_PARAGRAPH.LEFT,
        space_before=space_before,
        space_after=space_after,
    )
    run = add_text(p, text, size=size, bold=True)
    run.underline = underline
    return p


def add_ref_date(doc):
    p = doc.add_paragraph()
    set_paragraph_format(p, align=WD_ALIGN_PARAGRAPH.LEFT, space_before=4, space_after=8)
    tab_stops = p.paragraph_format.tab_stops
    tab_stops.add_tab_stop(Inches(7.0), WD_TAB_ALIGNMENT.RIGHT)
    add_text(p, f"Our Ref: {REF}", size=12, bold=True)
    add_text(p, "\t", size=12)
    add_text(p, f"Date: {DATE}", size=12, bold=True)
    return p


def add_addressee(doc):
    p = doc.add_paragraph()
    set_paragraph_format(p, align=WD_ALIGN_PARAGRAPH.LEFT, space_after=2)
    add_text(p, "To,", size=12)
    for line in BUYER_LINES:
        p = doc.add_paragraph()
        set_paragraph_format(p, align=WD_ALIGN_PARAGRAPH.LEFT, space_before=0, space_after=0, line=1.05)
        add_text(p, line, size=12, bold=True)
    doc.add_paragraph()


def add_subject_block(doc, subject, extra_lines=None):
    p = doc.add_paragraph()
    set_paragraph_format(p, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=4, space_after=2)
    add_text(p, f"Sub: {subject}", size=13, bold=True)

    p = doc.add_paragraph()
    set_paragraph_format(p, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=0, space_after=2)
    add_text(p, f"Tender Enquiry No / Bid Reference No: {BID_NO}", size=12, bold=True)
    p.runs[-1].underline = True

    p = doc.add_paragraph()
    set_paragraph_format(p, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=0, space_after=2)
    add_text(p, f"Dated: {BID_DATED}", size=12, bold=True)

    p = doc.add_paragraph()
    set_paragraph_format(p, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=0, space_after=8)
    add_text(p, f"Name of tender: {TENDER_NAME}", size=12, bold=True)

    if extra_lines:
        for line in extra_lines:
            p = doc.add_paragraph()
            set_paragraph_format(p, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=0, space_after=2)
            add_text(p, line, size=12, bold=True)


def add_dear_sir(doc):
    p = doc.add_paragraph()
    set_paragraph_format(p, align=WD_ALIGN_PARAGRAPH.LEFT, space_after=8)
    add_text(p, "Dear Sir,", size=12)


def add_clause(doc, number, title, body, *, space_before=8):
    p = doc.add_paragraph()
    set_paragraph_format(p, align=WD_ALIGN_PARAGRAPH.LEFT, space_before=space_before, space_after=2)
    add_text(p, f"{number}. {title}", size=12, bold=True)
    if body:
        add_body(doc, body, space_after=6)


def add_bullet(doc, text, *, indent=0.35):
    p = doc.add_paragraph()
    set_paragraph_format(p, align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_after=2, left=indent)
    add_text(p, text, size=12)
    return p


def add_signature_block(doc, *, include_name_lines=True):
    p = doc.add_paragraph()
    set_paragraph_format(p, align=WD_ALIGN_PARAGRAPH.LEFT, space_before=10, space_after=2)
    add_text(p, "Yours Sincerely", size=12)
    p = doc.add_paragraph()
    set_paragraph_format(p, align=WD_ALIGN_PARAGRAPH.LEFT, space_before=0, space_after=4)
    add_text(p, f"For {FIRM}", size=12, bold=True)

    table = doc.add_table(rows=1, cols=2)
    table.autofit = True
    table.allow_autofit = True
    left, right = table.rows[0].cells
    left.width = Inches(3.2)
    right.width = Inches(3.8)

    lp = left.paragraphs[0]
    set_paragraph_format(lp, align=WD_ALIGN_PARAGRAPH.LEFT, space_after=0)
    run = lp.add_run()
    run.add_picture(str(ASSETS / "seal.png"), width=Inches(1.35))

    rp = right.paragraphs[0]
    set_paragraph_format(rp, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=0)
    run = rp.add_run()
    run.add_picture(str(ASSETS / "signature.png"), width=Inches(2.35))

    if include_name_lines:
        p = doc.add_paragraph()
        set_paragraph_format(p, align=WD_ALIGN_PARAGRAPH.LEFT, space_before=4, space_after=0)
        add_text(p, f"{SIGNATORY} {DESIGNATION}", size=11)
        p = doc.add_paragraph()
        set_paragraph_format(p, align=WD_ALIGN_PARAGRAPH.LEFT, space_before=0, space_after=0)
        add_text(p, "(Signature, name and designation of the Authorised Signatory)", size=10, italic=True)
        p = doc.add_paragraph()
        set_paragraph_format(p, align=WD_ALIGN_PARAGRAPH.LEFT, space_before=0, space_after=0)
        add_text(p, "(Official Seal)", size=10, italic=True)


def start_letter(doc, subject, extra_lines=None):
    add_ref_date(doc)
    add_addressee(doc)
    add_subject_block(doc, subject, extra_lines=extra_lines)
    add_dear_sir(doc)


def configure_section(section):
    section.page_width = Inches(8.5)
    section.page_height = Inches(11)
    section.left_margin = Inches(0.75)
    section.right_margin = Inches(0.75)
    section.top_margin = Inches(1.72)
    section.bottom_margin = Inches(0.75)
    section.header_distance = Inches(0.22)
    section.footer_distance = Inches(0.35)

    header = section.header
    header.is_linked_to_previous = False
    hp = header.paragraphs[0]
    hp.clear()
    set_paragraph_format(hp, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=0, space_after=2)
    header_bottom_border(hp)
    run = hp.add_run()
    run.add_picture(str(ASSETS / "letterhead.png"), width=Inches(7.0))

    footer = section.footer
    footer.is_linked_to_previous = False
    fp = footer.paragraphs[0]
    fp.clear()
    set_paragraph_format(fp, align=WD_ALIGN_PARAGRAPH.LEFT, space_before=0, space_after=0)
    tab_stops = fp.paragraph_format.tab_stops
    tab_stops.add_tab_stop(Inches(3.5), WD_TAB_ALIGNMENT.CENTER)
    tab_stops.add_tab_stop(Inches(7.0), WD_TAB_ALIGNMENT.RIGHT)
    add_text(fp, f"Our Ref: {REF}", size=9, italic=True)
    add_text(fp, "\t", size=9)
    add_text(fp, f"{FIRM}  |  Bid Compliance Pack", size=9, italic=True)
    add_text(fp, "\t", size=9)
    add_text(fp, f"Date: {DATE}", size=9, italic=True)


def add_kyc_image_page(doc, title, image_paths, widths, *, with_signature=False, subtitle=None):
    p = doc.add_paragraph()
    set_paragraph_format(p, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=2, space_after=4)
    run = add_text(p, title, size=14, bold=True)
    run.underline = True

    p = doc.add_paragraph()
    set_paragraph_format(p, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=6)
    add_text(
        p,
        subtitle or f"Towards Vendor Code Creation  |  Bid {BID_NO}  |  {TENDER_NAME}",
        size=10,
        italic=True,
    )

    for path, width in zip(image_paths, widths):
        p = doc.add_paragraph()
        set_paragraph_format(p, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=2, space_after=4)
        run = p.add_run()
        run.add_picture(str(path), width=Inches(width))

    if with_signature:
        add_signature_block(doc)


# ---------------------------------------------------------------------------
# Letters
# ---------------------------------------------------------------------------

OPTION_CLAUSE = (
    "The Purchaser reserves the right to increase or decrease the quantity to be ordered up to "
    "25 percent of bid quantity at the time of placement of contract. The purchaser also reserves "
    "the right to increase the ordered quantity up to 25% of the contracted quantity during the "
    "currency of the contract at the contracted rates. The delivery period of quantity shall "
    "commence from the last date of original delivery order and in cases where option clause is "
    "exercised during the extended delivery period the additional time shall commence from the last "
    "date of extended delivery period. The additional delivery time shall be (Increased quantity ÷ "
    "Original quantity) × Original delivery period (in days), subject to minimum of 30 days. If the "
    "original delivery period is less than 30 days, the additional time equals the original delivery "
    "period. The Purchaser may extend this calculated delivery duration up to the original delivery "
    "period while exercising the option clause. Bidders must comply with these terms."
)

WARRANTY_SERVICE = (
    "Timely Servicing / rectification of defects during warranty period: After having been notified "
    "of the defects / service requirement during warranty period, Seller has to complete the required "
    "Service / Rectification within 3 days time limit. If the Seller fails to complete service / "
    "rectification with defined time limit, a penalty of 0.5% of Unit Price of the product shall be "
    "charged as penalty for each week of delay from the seller. Seller can deposit the penalty with "
    "the Buyer directly else the Buyer shall have a right to recover all such penalty amount from the "
    "Performance Security (PBG). Cumulative Penalty cannot exceed more than 10% of the total contract "
    "value after which the Buyer shall have the right to get the service / rectification done from "
    "alternate sources at the risk and cost of the Seller besides forfeiture of PBG. Seller shall be "
    "liable to re-imburse the cost of such service / rectification to the Buyer."
)


def letter_terms(doc):
    start_letter(doc, "Buyer Added Bid Specific Terms and Conditions")
    add_body(
        doc,
        f"We M/s {FIRM} accept to all the terms and conditions which are detailed below:",
        space_after=10,
    )

    add_clause(doc, "1", "Generic: OPTION CLAUSE", OPTION_CLAUSE, space_before=2)

    add_clause(
        doc,
        "2",
        "Generic",
        "Actual delivery (and Installation & Commissioning (if covered in scope of supply)) is to be done at following address:",
    )
    for line in [
        "16 RAPID Signal Regiment",
        "Sadhuwali Cantt",
        "Sriganganagar",
        "Rajasthan",
        "PIN-335001",
    ]:
        add_bullet(doc, line, indent=0.5)
    add_body(
        doc,
        "We confirm that Supply, Installation, Testing, Configuration, Commissioning and Training "
        "shall be carried out at the above consignee location within 45 days as stipulated in the bid.",
        space_after=6,
    )

    add_clause(
        doc,
        "3",
        "Generic – Bidder financial standing",
        "The bidder should not be under liquidation, court receivership or similar proceedings, "
        "should not be bankrupt. Bidder to upload undertaking to this effect with bid. "
        "A separate Bidder Financial Standing undertaking is enclosed with this pack.",
    )

    add_clause(
        doc,
        "4",
        "Generic – Vendor Code Creation",
        "Bidder shall submit the following documents along with their bid for Vendor Code Creation:",
    )
    for item in [
        "a. Copy of PAN Card.",
        "b. Copy of GSTIN.",
        "c. Copy of Cancelled Cheque.",
        "d. Copy of EFT Mandate duly certified by Bank.",
    ]:
        add_bullet(doc, item)
    add_body(
        doc,
        "The above documents (PAN, GSTIN, EFT Mandate / Bank details and Udyam Registration) are enclosed herewith.",
    )

    add_clause(
        doc,
        "5",
        "Generic – Experience Criteria",
        "The Bidder or its OEM {themselves or through reseller(s)} should have regularly, manufactured "
        "and supplied same or similar Category Products to any Central / State Govt Organization / PSU "
        "for 3 years before the bid opening date. Copies of relevant contracts shall be submitted along "
        "with the bid in support of having supplied some quantity during each of the year. We confirm "
        "compliance and will upload the supporting experience documents with the bid.",
    )

    add_clause(
        doc,
        "6",
        "Generic – Malicious Code Certificate",
        "The seller should upload the Malicious Code Certificate in the bid. A separate Malicious Code "
        "Certificate in the prescribed format is enclosed with this pack.",
    )

    add_clause(
        doc,
        "7",
        "Generic – IPv6 readiness",
        "IT equipment shall be IPv6 ready from day one. We confirm that the Radio Telephony Simulator "
        "and associated IT equipment offered under this bid shall be IPv6 ready from day one.",
    )

    add_clause(
        doc,
        "8",
        "Generic – Non return of Hard Disk",
        "As per Buyer organization’s Security Policy, Faulty Hard Disk of Servers/Desktop Computers/ "
        "Laptops etc. will not be returned back to the OEM/supplier against warranty replacement. "
        "We accept this condition in full.",
    )

    add_clause(
        doc,
        "9",
        "Generic – Shelf Life",
        "The Product/Spare parts to be supplied as part of the services must have minimum 7 Shelf Life. "
        "On the date of supply, minimum 7 usable shelf life should be available / balance. We confirm "
        "compliance with the shelf-life condition stipulated in the bid.",
    )

    add_clause(
        doc,
        "10",
        "OEM – Imported Products",
        "In case of imported products, OEM or Authorized Seller of OEM should have a registered office "
        "in India to provide after sales service support in India. We confirm that after-sales service "
        "support shall be provided in India from our registered office at Secunderabad, with service "
        "coverage for the consignee State of Rajasthan.",
    )

    add_clause(
        doc,
        "11",
        "Forms of EMD and PBG – Banker’s Cheque",
        "Bidders can also submit the EMD with Banker’s Cheque in favour of Commanding Officer, "
        "16 RAPID Signal Regiment payable at Sriganganagar. Bidder has to upload scanned copy / proof "
        "of the BC along with bid and has to ensure delivery of hardcopy to the Buyer within 5 days of "
        "Bid End date / Bid Opening date. EMD Amount as per bid: Rs. 18,000/- (Rupees Eighteen Thousand only). "
        "Advisory Bank: State Bank of India. We shall comply as applicable, including any valid EMD exemption documents.",
    )

    add_clause(
        doc,
        "12",
        "Forms of EMD and PBG – Performance Security (FDR / PBG / e-PBG)",
        "Successful Bidder can submit the Performance Security in the form of Fixed Deposit Receipt also "
        "(besides PBG which is allowed as per GeM GTC). FDR should be made out or pledged in the name of "
        "Commanding Officer, 16 RAPID Signal Regiment A/C (Name of the Seller). ePBG Percentage: 3.00%. "
        "Duration of ePBG required: 38 Months. We undertake to submit PBG / e-PBG / FDR as required "
        "within the stipulated time after award of contract.",
    )

    add_clause(
        doc,
        "13",
        "Financial Criteria – NET WORTH",
        "Net Worth of the OEM should be positive as per the last audited financial statement. "
        "We confirm that the Net Worth is positive as per the last audited financial statement and "
        "supporting documents shall be uploaded with the bid.",
    )

    add_clause(
        doc,
        "14",
        "Certificates / Documents",
        "Bidder's offer is liable to be rejected if they don’t upload any of the certificates / documents "
        "sought in the Bid document, ATC and Corrigendum if any. We undertake to upload all certificates "
        "and documents sought in the Bid, ATC and any Corrigendum.",
    )

    add_clause(
        doc,
        "15",
        "Scope of Supply",
        "Scope of supply (Bid price to include all cost components): Supply, Installation, Testing and "
        "Commissioning of Goods. Our quoted price shall include all such cost components.",
    )

    add_clause(
        doc,
        "16",
        "Certificates – ISO 9001",
        "The bidder or the OEM of the offered products must have ISO 9001 certification. "
        "We confirm compliance and shall upload the ISO 9001 certificate with the bid.",
    )

    add_clause(
        doc,
        "17",
        "Buyer Added Bid Specific ATC",
        "We agree to all Buyer Added text based ATC clauses. A separate ATC acceptance letter reproducing "
        "the said clauses is enclosed with this pack.",
    )

    add_clause(
        doc,
        "18",
        "Turnover – Bidder Turn Over Criteria",
        "The minimum average annual financial turnover of the bidder during the last three years, ending "
        "on 31st March of the previous financial year, should be as indicated in the bid document "
        "(Rs. 3 Lakh). Documentary evidence in the form of certified Audited Balance Sheets / CA certificate "
        "shall be uploaded with the bid.",
    )

    add_clause(
        doc,
        "19",
        "Turnover – OEM Turn Over Criteria",
        "The minimum average annual financial turnover of the OEM of the offered product during the last "
        "three years, ending on 31st March of the previous financial year, should be as indicated in the "
        "bid document (Rs. 24 Lakh). Documentary evidence shall be uploaded with the bid.",
    )

    add_clause(
        doc,
        "20",
        "Service & Support – Availability of Service Centres",
        "Bidder/OEM must have a Functional Service Centre in the State of each Consignee's Location in "
        "case of carry-in warranty. (Not applicable in case of goods having on-site warranty). If service "
        "center is not already there at the time of bidding, successful bidder / OEM shall have to establish "
        "one within 30 days of award of contract. Payment shall be released only after submission of "
        "documentary evidence of having Functional Service Centre. The offered supply is with on-site "
        "warranty. For any service related or warranty claims or issues please contact the address below.",
    )
    add_body(doc, "For any service related or warranty claims or issues please contact below address:", bold=True)
    for line in [
        f"Address: {FIRM}",
        FIRM_ADDRESS,
        f"Tele: {FIRM_PHONE}",
        f"Mobile: {FIRM_MOBILE}",
        f"Email: {FIRM_EMAIL}",
    ]:
        add_bullet(doc, line, indent=0.5)

    add_clause(
        doc,
        "21",
        "Service & Support – Dedicated / Toll Free Telephone No. for Service Support",
        f"BIDDER/OEM must have Dedicated/toll Free Telephone No. for Service Support. "
        f"Dedicated service support telephone: {FIRM_PHONE} / {FIRM_MOBILE}.",
    )

    add_clause(
        doc,
        "22",
        "Service & Support – Escalation Matrix",
        "Bidder/OEM must provide Escalation Matrix of Telephone Numbers for Service Support. "
        "A separate Escalation Matrix is enclosed with this pack.",
    )

    add_clause(doc, "23", "Warranty – Timely Servicing / rectification of defects", WARRANTY_SERVICE)

    add_clause(
        doc,
        "24",
        "Warranty period",
        "Warranty period of the supplied products shall be 3 years from the date of final acceptance of "
        "goods or after completion of installation, commissioning & testing of goods (if included in the "
        "scope of supply), at consignee location. OEM Warranty certificates must be submitted by Successful "
        "Bidder at the time of delivery of Goods. The seller should guarantee the rectification of goods in "
        "case of any break down during the guarantee period. Seller should have well established Installation, "
        "Commissioning, Training, Troubleshooting and Maintenance Service group in INDIA for attending the "
        "after sales service. Details of Service Centres near consignee destinations are to be uploaded along "
        "with the bid. As per Buyer ATC, we shall also provide AMC of 4 years after the warranty period.",
    )

    add_clause(
        doc,
        "25",
        "Past Performance / Evaluation / Other bid conditions",
        "We also accept Past Performance (70%), Two Packet Bid, Reverse Auction (H1-Highest Priced Bid "
        "Elimination), Total value wise evaluation, MII Purchase Preference, MSE Purchase Preference, "
        "and all other conditions published in Bid Number GEM/2026/B/7735756 dated 29-07-2026, including "
        "GeM General Terms and Conditions.",
    )

    add_body(
        doc,
        "We M/s Dynotech Solutions hereby confirm our unconditional acceptance of all Buyer Added Bid "
        "Specific Terms and Conditions, ATC clauses, and GeM GTC applicable to this bid.",
        space_after=8,
    )
    add_signature_block(doc)


def letter_nda(doc):
    start_letter(doc, "NON DISCLOSURE DECLARATION CERTIFICATE")
    add_body(
        doc,
        f"1. I M/s. {FIRM} hereby declare that we shall not disclose the contract or any provision, "
        "specification, plan, design, pattern, sample or information thereof to any third party during "
        "and after expiry of Contract.",
    )
    add_body(
        doc,
        "2. If defying the norms as per the Contract a legal action may be taken against me as per the "
        "existing Rules.",
    )
    add_signature_block(doc)


def letter_atc(doc):
    start_letter(doc, "Buyer ATC")
    add_body(
        doc,
        f"We M/s {FIRM}, agree to all the Buyer added text based ATC clauses mentioned below.",
    )
    add_heading_line(doc, "Buyer Added Bid Specific ATC", size=13, center=True, underline=True)
    add_heading_line(doc, "Buyer Added text based ATC clauses", size=12, space_before=2)

    clauses = [
        (
            "1",
            f"I M/s {FIRM} hereby declare that I shall not disclose the contract or any provision, "
            "specifications, plan, design, pattern, sample or information thereof to any third party "
            "during and after expiry of contract (Non disclosure of supply order certificate).",
        ),
        (
            "2",
            "If defying the norms as per the contract a legal action may be taken against me as per existing rules.",
        ),
        (
            "3",
            "Payment. Payment should be made to L1 vendor after successful of installation and commissioning. "
            "We agree that payment shall be released after successful installation and commissioning.",
        ),
        (
            "4",
            "Years of Manufacturer. Bidder should provide 2025 or later manufactured product. "
            "We confirm that the Radio Telephony Simulator offered shall be manufactured in the year 2025 or later.",
        ),
        (
            "5",
            "Generic. Installation, Commissioning, Testing, Configuration, Training (if any – whichever is "
            "applicable as per scope of supply) is to be carried out by OEM / OEM certified resource or OEM "
            "authorized reseller. We confirm compliance.",
        ),
        (
            "6",
            "The Bidder shall provide a MII/Local Content Certificate. A separate Declaration of Local Content "
            "is enclosed with this pack.",
        ),
        (
            "7",
            "PBG. Successful bidder can submit the Performance Security in the form of a Performance Bank "
            "Guarantee (PBG)/Electronic PBG (e-PBG) issued by an Indian Public or Private Sector Scheduled "
            "Commercial Bank (SCB) or Fixed Deposit Receipt (FDR) from any Indian Public or Private Sector SCB. "
            "We undertake to submit the same as required.",
        ),
        (
            "8",
            "Bidder Should be provided minimum warranty of 3 year and AMC of 4 Year, as equipment being "
            "procured for this project. We confirm minimum on-site warranty of 3 (three) years and AMC of "
            "4 (four) years.",
        ),
        (
            "9",
            "Bidder should be provided DEMO of Radio Telephoney Simulator through VC before bid participated / "
            "after opening of bid by your firm. We confirm that we shall provide DEMO of Radio Telephony "
            "Simulator through Video Conference as required by the Buyer.",
        ),
    ]
    for num, text in clauses:
        p = doc.add_paragraph()
        set_paragraph_format(p, align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_before=4, space_after=6)
        add_text(p, f"{num}. ", size=12, bold=True)
        add_text(p, text, size=12)

    add_body(
        doc,
        f"We M/s {FIRM} hereby accept all the above Buyer Added text based ATC clauses without any deviation.",
    )
    add_signature_block(doc)


def letter_oem(doc):
    p = doc.add_paragraph()
    set_paragraph_format(p, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=0, space_after=8)
    run = add_text(p, "MANUFACTURER AUTHORIZATION CERTIFICATE", size=14, bold=True)
    run.underline = True
    start_letter(doc, "OEM Authorization")
    add_body(
        doc,
        f"We, M/s {FIRM}, are the manufacturer / OEM of the offered Radio Telephony Simulator. "
        "We can develop, manufacture and deliver the deliverables as per the Buyer Specification Document "
        "and scope of work (Supply, Installation, Testing and Commissioning) within the delivery period "
        "of 45 days at 16 RAPID Signal Regiment, Sadhuwali Cantt, Sriganganagar, Rajasthan – 335001.",
    )
    add_body(
        doc,
        "We further confirm that we shall provide after-sales service support in India, including "
        "warranty of 3 years and AMC of 4 years, from our registered office and service network.",
    )
    add_signature_block(doc)


def letter_malicious(doc):
    start_letter(doc, "Malicious Code Certificate")
    add_body(
        doc,
        f"The seller should upload following certificate in the bid. We M/s {FIRM} hereby certify as under:",
    )
    add_body(
        doc,
        "(a) This is to certify that the Hardware and the Software being offered, as part of the contract, "
        "does not contain Embedded Malicious code that would activate procedures to :-",
    )
    add_bullet(doc, "(i) Inhibit the desires and designed function of the equipment.", indent=0.5)
    add_bullet(doc, "(ii) Cause physical damage to the user or equipment during the exploitation.", indent=0.5)
    add_bullet(doc, "(iii) Tap information resident or transient in the equipment/network.", indent=0.5)
    add_body(
        doc,
        "(b) The firm will be considered to be in breach of the procurement contract, in case physical damage, "
        "loss of information or infringements related to copyright and Intellectual Property Right (IPRs) are "
        "caused due to activation of any such malicious code in embedded software.",
    )
    add_body(
        doc,
        f"We M/s {FIRM} undertake full responsibility for the above certification in respect of Bid "
        f"No. {BID_NO} for {TENDER_NAME}.",
    )
    add_signature_block(doc)


def letter_land_border(doc):
    start_letter(
        doc,
        "Compliance of Terms & Conditions as mentioned in GeM GTC Clause 26 and Govt of India "
        "Min of Fin OM letter No F.7/10/2021-PPD(1) dated 23 Feb 2023",
    )
    add_body(
        doc,
        "I/We have read the clause regarding restrictions on procurement from a bidder of a country which "
        "shares a land border with India and on sub-contracting to contractors from such countries as given "
        "in GeM GTC clause 26 and Govt of India Min of Fin OM letter No F.7/10/2021-PPD(1) dated 23 Feb 2023 "
        "and certify that I/We are eligible to bid in the ibid project being compliant to the terms and "
        "conditions mentioned in the said GOI, MOF, Office Memorandum.",
    )
    add_body(
        doc,
        "I/We further certify that we are not from a country which shares a land border with India, or if "
        "from such a country, we are registered with the Competent Authority as required. Any false "
        "declaration and non-compliance of this would be a ground for immediate termination of the contract "
        "and further legal action in accordance with the laws.",
    )
    p = doc.add_paragraph()
    set_paragraph_format(p, align=WD_ALIGN_PARAGRAPH.LEFT, space_before=6, space_after=8)
    add_text(p, "Name and Signature of the Authorised Signatory", size=12, italic=True)
    add_signature_block(doc)


def letter_financial(doc):
    start_letter(doc, "Bidder Financial Standing")
    add_body(
        doc,
        "Prospective bidder to submit an undertaking stating that the bidder firm as per the format given below:",
    )
    add_body(doc, f"I/We M/s {FIRM} hereby declare that:")
    add_body(
        doc,
        "(i) I/We are not under liquidation, court receivership or similar proceedings, and we are not bankrupt. "
        "No such proceedings are pending in any court of law against our firm.",
    )
    add_body(
        doc,
        "(ii) I/We have not been debarred / banned / Blacklisted by any Government / semi Government "
        "organization / establishment during last five (05) years.",
    )
    add_body(
        doc,
        "(iii) Net Worth of the OEM / bidder is positive as per the last audited financial statement, "
        "as required under the Financial Criteria of the bid.",
    )
    add_signature_block(doc)


def letter_mii(doc):
    p = doc.add_paragraph()
    set_paragraph_format(p, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=0, space_after=6)
    run = add_text(p, "Declaration of Local Content by Local supplier", size=14, bold=True)
    run.underline = True

    p = doc.add_paragraph()
    set_paragraph_format(p, align=WD_ALIGN_PARAGRAPH.LEFT, space_after=6)
    add_text(p, "Subject: ", size=12, bold=True)
    add_text(p, "Public Procurement (Preference to Make In India)", size=12, bold=True)

    p = doc.add_paragraph()
    set_paragraph_format(p, align=WD_ALIGN_PARAGRAPH.LEFT, space_after=4)
    run = add_text(p, "References:", size=12, bold=True)
    run.underline = True

    add_body(
        doc,
        "Preference to Make in India including counter offering will be as per the Public Procurement "
        "(Preference to Make in India), Order 2017 available in the following links:",
        space_after=4,
    )
    links = [
        "https://dipp.gov.in/public-procurements",
        "http://dipp.nic.in/sites/default/files/publicProcurement_MakeinIndia_15June2017.pdf",
        "http://dipp.nic.in/sites/default/files/Revised-PPP-MII-Order-2017_28052018.pdf",
        "https://dipp.gov.in/sites/default/files/PPP-MII%20Order%20dt%2029th%20May%2019_0.pdf",
        "https://dipp.gov.in/sites/default/files/PPP%20MII%20Order%20dated%204th%20June%202020.pdf",
    ]
    for url in links:
        p = doc.add_paragraph()
        set_paragraph_format(p, align=WD_ALIGN_PARAGRAPH.LEFT, space_after=1, left=0.25)
        add_text(p, url, size=10, color=RGBColor(0x05, 0x63, 0xC1))

    add_body(
        doc,
        "We hereby declare with reference to above subject and references that",
        space_after=4,
    )
    p = doc.add_paragraph()
    set_paragraph_format(p, align=WD_ALIGN_PARAGRAPH.LEFT, space_after=6)
    run = add_text(p, f"M/s {FIRM} ", size=12, bold=True)
    run.underline = True
    add_text(p, "(Tick whichever is applicable as below)", size=11, italic=True)

    add_body(
        doc,
        "☑  “Class-I local supplier” meeting the requirement of minimum local content equal to 50% "
        "(fifty percent) or more defined in the above government notification for the goods and services.",
    )
    add_body(
        doc,
        "☐  “Class-II local supplier” meeting the requirement of minimum local content equal to 20% "
        "(twenty percent) or more but less than 50%.",
    )

    add_body(doc, "Please mention the details against the following:", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER)

    details = [
        ("Tender Enquiry No", f"{BID_NO}    Dated: {BID_DATED}"),
        ("Name of Tender", TENDER_NAME),
        ("Type of Supplier (Class-I/Class-II)", "Class – I Supplier"),
        ("Product", TENDER_NAME),
        ("Project", TENDER_NAME),
        ("Quantity", "01 Set"),
        ("Consignee", "16 RAPID Signal Regiment, Sriganganagar, Rajasthan – 335001"),
    ]
    table = doc.add_table(rows=len(details), cols=2)
    table.autofit = True
    set_table_borders(table, sz="6")
    for i, (k, v) in enumerate(details):
        c0, c1 = table.rows[i].cells
        c0.text = ""
        c1.text = ""
        p0 = c0.paragraphs[0]
        set_paragraph_format(p0, align=WD_ALIGN_PARAGRAPH.LEFT, space_before=2, space_after=2)
        add_text(p0, k, size=11, bold=True)
        p1 = c1.paragraphs[0]
        set_paragraph_format(p1, align=WD_ALIGN_PARAGRAPH.LEFT, space_before=2, space_after=2)
        add_text(p1, v, size=11)
        c0.width = Inches(2.6)
        c1.width = Inches(4.4)

    p = doc.add_paragraph()
    set_paragraph_format(p, align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_before=8, space_after=6)
    add_text(p, "Details of location at which local value addition will be made is as follows:", size=12)
    p = doc.add_paragraph()
    set_paragraph_format(p, align=WD_ALIGN_PARAGRAPH.LEFT, space_after=8)
    run = add_text(p, f"M/s {FIRM}, {FIRM_ADDRESS}", size=12, bold=True)
    run.underline = True

    add_body(
        doc,
        "We also understand that the false declarations will be in breach of the code of Integrity under "
        "rule 175(1)(i)(h) of the General Financial Rules for which a bidder or its successors can be "
        "debarred for up to two years as per Rule 151(iii) of the General Financial Rules along with such "
        "other actions as may be permissible under law.",
    )

    p = doc.add_paragraph()
    set_paragraph_format(p, align=WD_ALIGN_PARAGRAPH.LEFT, space_before=8, space_after=2)
    add_text(p, f"Place: {PLACE}", size=12)
    p = doc.add_paragraph()
    set_paragraph_format(p, align=WD_ALIGN_PARAGRAPH.LEFT, space_before=0, space_after=4)
    add_text(p, f"Date: {DATE}", size=12)
    p = doc.add_paragraph()
    set_paragraph_format(p, align=WD_ALIGN_PARAGRAPH.LEFT, space_after=4)
    add_text(p, f"Authorized Signature M/s {FIRM}", size=12, bold=True)
    add_text(p, "  (Signature and seal)", size=11, italic=True)
    add_signature_block(doc, include_name_lines=True)


def letter_bank(doc):
    add_ref_date(doc)
    p = doc.add_paragraph()
    set_paragraph_format(p, align=WD_ALIGN_PARAGRAPH.LEFT, space_after=2)
    add_text(p, "To", size=12)
    for line in [FIRM, "Flat No: 213, MNK constructions", "New Bhoiguda", "Secunderabad – 500 003"]:
        p = doc.add_paragraph()
        set_paragraph_format(p, align=WD_ALIGN_PARAGRAPH.LEFT, space_before=0, space_after=0)
        add_text(p, line, size=12)
    p = doc.add_paragraph()
    set_paragraph_format(p, align=WD_ALIGN_PARAGRAPH.LEFT, space_before=8, space_after=6)
    add_text(p, "Dear Sir,", size=12)

    p = doc.add_paragraph()
    set_paragraph_format(p, align=WD_ALIGN_PARAGRAPH.LEFT, space_after=8)
    add_text(p, "Sub: Account details confirmation / EFT Mandate", size=13, bold=True)

    add_body(doc, "Please find details for bank RTGS/NEFT transaction.")

    table = doc.add_table(rows=len(BANK), cols=2)
    set_table_borders(table, sz="6")
    for i, (k, v) in enumerate(BANK.items()):
        c0, c1 = table.rows[i].cells
        c0.text = ""
        c1.text = ""
        p0 = c0.paragraphs[0]
        set_paragraph_format(p0, align=WD_ALIGN_PARAGRAPH.LEFT, space_before=3, space_after=3)
        add_text(p0, f"{i+1}. {k}", size=12, bold=True)
        p1 = c1.paragraphs[0]
        set_paragraph_format(p1, align=WD_ALIGN_PARAGRAPH.LEFT, space_before=3, space_after=3)
        add_text(p1, v, size=12)
        c0.width = Inches(3.4)
        c1.width = Inches(3.6)

    add_body(
        doc,
        "The above account details may please be used for all electronic payments against Bid "
        f"{BID_NO} / resulting contract. Copy of cancelled cheque shall also be submitted as required "
        "for Vendor Code Creation.",
        space_after=8,
    )

    p = doc.add_paragraph()
    set_paragraph_format(p, align=WD_ALIGN_PARAGRAPH.LEFT, space_after=4)
    add_text(p, "Thanking you", size=12)

    table = doc.add_table(rows=1, cols=2)
    left, right = table.rows[0].cells
    lp = left.paragraphs[0]
    set_paragraph_format(lp, align=WD_ALIGN_PARAGRAPH.LEFT, space_after=2)
    add_text(lp, f"For {FIRM}", size=12, bold=True)
    lp2 = left.add_paragraph()
    set_paragraph_format(lp2, align=WD_ALIGN_PARAGRAPH.LEFT, space_after=0)
    run = lp2.add_run()
    run.add_picture(str(ASSETS / "seal.png"), width=Inches(1.2))
    lp3 = left.add_paragraph()
    set_paragraph_format(lp3, space_after=0)
    add_text(lp3, "Authorized Signatory", size=11, italic=True)

    rp = right.paragraphs[0]
    set_paragraph_format(rp, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
    add_text(rp, "Bankers Signature With Stamp", size=12, bold=True)
    rp2 = right.add_paragraph()
    set_paragraph_format(rp2, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=0)
    add_text(rp2, "(Union Bank of India, Stn. Rd, Sec’bad)", size=10, italic=True)
    rp3 = right.add_paragraph()
    set_paragraph_format(rp3, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=18, space_after=0)
    add_text(rp3, "IFSC: UBIN0541150", size=11)


def letter_escalation(doc):
    start_letter(doc, "Escalation Matrix For Service Support / Dedicated Telephone")
    add_body(
        doc,
        f"We M/s {FIRM} hereby submit the Escalation Matrix of Telephone Numbers for Service Support "
        "and Dedicated / Toll Free Telephone No. as required under Buyer Added Bid Specific Terms and Conditions.",
    )
    add_body(
        doc,
        "Warranty offered is on-site. Service centre / support contact for consignee location "
        "(Sri Ganganagar / Rajasthan) is as under. If an additional local functional service centre is required, "
        "the same shall be established within 30 days of award of contract.",
    )

    headers = ["Level", "Name / Desk", "Designation", "Contact No.", "Email"]
    rows = [
        ["Level 1", "Support Desk", "Service Engineer", f"{FIRM_PHONE}\n9491060686", FIRM_EMAIL],
        ["Level 2", SIGNATORY, f"{DESIGNATION} / Head", "9963504044", FIRM_EMAIL],
        ["Level 3", FIRM, "Management Escalation", FIRM_PHONE, FIRM_EMAIL],
    ]
    table = doc.add_table(rows=1 + len(rows), cols=5)
    set_table_borders(table, sz="6")
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = ""
        shade_cell(cell, "1F4E79")
        p = cell.paragraphs[0]
        set_paragraph_format(p, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=3, space_after=3)
        add_text(p, h, size=10, bold=True, color=RGBColor(255, 255, 255))
    for r, row in enumerate(rows):
        for c, val in enumerate(row):
            cell = table.rows[r + 1].cells[c]
            cell.text = ""
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            p = cell.paragraphs[0]
            set_paragraph_format(p, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=4, space_after=4)
            add_text(p, val, size=10)

    add_body(doc, "Service Centre / Office Address:", bold=True)
    add_body(doc, f"{FIRM}, {FIRM_ADDRESS}. Tele: {FIRM_PHONE}. Email: {FIRM_EMAIL}.")
    add_body(
        doc,
        "Working hours: 0930 hrs to 1800 hrs (Monday to Saturday). Emergency support on call during warranty "
        "and AMC period. Defect rectification during warranty shall be completed within 3 days of notification, "
        "as stipulated in the bid.",
    )
    add_signature_block(doc)


def letter_other_declarations(doc):
    start_letter(doc, "Additional Technical / Commercial Declarations")
    add_body(
        doc,
        f"We M/s {FIRM} hereby declare and confirm the following in respect of Bid {BID_NO} "
        f"for {TENDER_NAME}:",
    )

    items = [
        (
            "A. IPv6 Readiness",
            "IT equipment offered as part of the Radio Telephony Simulator shall be IPv6 ready from day one.",
        ),
        (
            "B. Non-return of Hard Disk",
            "As per Buyer organization’s Security Policy, faulty Hard Disk of Servers / Desktop Computers / "
            "Laptops etc. will not be returned back to the OEM/supplier against warranty replacement. We accept "
            "this condition in full.",
        ),
        (
            "C. Shelf Life",
            "The Product / Spare parts to be supplied as part of the services shall have minimum 7 Shelf Life. "
            "On the date of supply, minimum 7 usable shelf life shall be available / balance.",
        ),
        (
            "D. Year of Manufacture",
            "The product offered shall be manufactured in the year 2025 or later.",
        ),
        (
            "E. Installation, Commissioning, Testing, Configuration & Training",
            "Installation, Commissioning, Testing, Configuration and Training (as applicable as per scope of "
            "supply) shall be carried out by OEM / OEM certified resource or OEM authorized reseller at "
            "16 RAPID Signal Regiment, Sadhuwali Cantt, Sriganganagar, Rajasthan – 335001.",
        ),
        (
            "F. Warranty and AMC",
            "We shall provide minimum on-site warranty of 3 (three) years from the date of final acceptance / "
            "completion of installation, commissioning & testing, and Comprehensive AMC of 4 (four) years "
            "thereafter, as equipment being procured for this project.",
        ),
        (
            "G. Product Demonstration",
            "We shall provide DEMO of Radio Telephony Simulator through Video Conference before bid "
            "participation / after opening of bid, as required by the Buyer.",
        ),
        (
            "H. ISO 9001",
            "The bidder / OEM of the offered products has ISO 9001 certification. Copy of the certificate "
            "shall be uploaded with the bid.",
        ),
        (
            "I. Scope of Supply / Price",
            "Bid price includes all cost components towards Supply, Installation, Testing and Commissioning "
            "of Goods at the consignee location.",
        ),
        (
            "J. Delivery Period",
            "Delivery, installation and commissioning shall be completed within 45 days at the consignee location.",
        ),
    ]
    for title, body in items:
        p = doc.add_paragraph()
        set_paragraph_format(p, align=WD_ALIGN_PARAGRAPH.LEFT, space_before=6, space_after=2)
        add_text(p, title, size=12, bold=True)
        add_body(doc, body, space_after=4)

    add_signature_block(doc)


def letter_boq(doc):
    add_ref_date(doc)
    add_addressee(doc)
    p = doc.add_paragraph()
    set_paragraph_format(p, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=4, space_after=4)
    run = add_text(p, "BOQ COMPLIANCE", size=16, bold=True)
    run.underline = True
    p = doc.add_paragraph()
    set_paragraph_format(p, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=8)
    add_text(p, f"Bid Reference No: {BID_NO}    |    Name of tender: {TENDER_NAME}", size=11, bold=True)

    add_body(
        doc,
        "We confirm 100% compliance to the Buyer Specification Document and BoQ specification uploaded "
        "on GeM for the following item. Bid price includes Supply, Installation, Testing and Commissioning.",
    )

    headers = ["Ser", "Nomenclature", "A/U", "Qty", "Yes/No"]
    rows = [
        ["(a)", "Radio Telephony Simulator as per Buyer Specification Document uploaded on GeM (Item Category: Radio Telephoney Simulator)", "Set", "01", "Yes"],
        ["(b)", "Supply, Installation, Testing, Configuration, Commissioning and Training at consignee location", "Job", "01", "Yes"],
        ["(c)", "On-site Warranty – 03 Years from date of final acceptance / installation, commissioning & testing", "Job", "01", "Yes"],
        ["(d)", "Comprehensive AMC – 04 Years after expiry of warranty", "Job", "01", "Yes"],
        ["(e)", "Product manufactured in year 2025 or later; IPv6 ready from day one", "—", "—", "Yes"],
        ["(f)", "Delivery at 16 RAPID Signal Regiment, Sadhuwali Cantt, Sriganganagar, Rajasthan – 335001 within 45 days", "—", "—", "Yes"],
    ]

    table = doc.add_table(rows=1 + len(rows), cols=5)
    set_table_borders(table, sz="8")
    widths = [0.7, 4.15, 0.7, 0.55, 0.9]
    for i, h in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = ""
        shade_cell(cell, "1F4E79")
        p = cell.paragraphs[0]
        set_paragraph_format(p, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=3, space_after=3)
        add_text(p, h, size=10, bold=True, color=RGBColor(255, 255, 255))
        cell.width = Inches(widths[i])
    for r, row in enumerate(rows):
        prevent_row_split(table.rows[r + 1])
        for c, val in enumerate(row):
            cell = table.rows[r + 1].cells[c]
            cell.text = ""
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            p = cell.paragraphs[0]
            align = WD_ALIGN_PARAGRAPH.LEFT if c == 1 else WD_ALIGN_PARAGRAPH.CENTER
            set_paragraph_format(p, align=align, space_before=4, space_after=4)
            add_text(p, val, size=10, bold=(c == 0 or c == 4))
            cell.width = Inches(widths[c])

    p = doc.add_paragraph()
    set_paragraph_format(p, align=WD_ALIGN_PARAGRAPH.LEFT, space_before=10, space_after=4)
    add_text(p, "Agreed by Dynotech Solutions:  YES", size=13, bold=True)

    add_body(
        doc,
        "We M/s Dynotech Solutions hereby confirm that the offered Radio Telephony Simulator fully complies "
        "with the Buyer Specification Document, technical specifications, ATC and all terms of Bid "
        f"{BID_NO}. There is no deviation.",
    )
    add_signature_block(doc)


def letter_cover(doc):
    """Simple inner cover listing enclosed documents."""
    add_ref_date(doc)
    add_addressee(doc)
    p = doc.add_paragraph()
    set_paragraph_format(p, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=6, space_after=8)
    run = add_text(p, "BID COMPLIANCE DOCUMENT SET", size=16, bold=True)
    run.underline = True
    add_dear_sir(doc)
    add_body(
        doc,
        f"Please find enclosed herewith our bid compliance documents in respect of GeM Bid Number "
        f"{BID_NO} dated {BID_DATED} for procurement of {TENDER_NAME} (Quantity: 01 Set) for "
        "16 RAPID Signal Regiment, Sadhuwali Cantt, Sriganganagar, Rajasthan – 335001.",
    )
    add_body(doc, "The following documents form part of this pack:", bold=True)

    docs = [
        "1.  Acceptance of Buyer Added Bid Specific Terms and Conditions",
        "2.  Copy of PAN Card (Vendor Code Creation)",
        "3.  EFT Mandate / Bank Account details (Vendor Code Creation)",
        "4.  Copy of GST Registration Certificate (GSTIN: 36ARAPC0373R2ZN)",
        "5.  Udyam Registration Certificate (UDYAM-TS-02-0054053)",
        "6.  Non Disclosure Declaration Certificate",
        "7.  Acceptance of Buyer Added text based ATC clauses",
        "8.  Manufacturer / OEM Authorization Certificate",
        "9.  Malicious Code Certificate",
        "10. Land Border / GeM GTC Clause 26 Compliance",
        "11. Bidder Financial Standing & Positive Net Worth Undertaking",
        "12. Declaration of Local Content (Class-I Local Supplier – Make in India)",
        "13. Escalation Matrix / Dedicated Service Telephone / Service Centre",
        "14. Additional Technical & Commercial Declarations (IPv6, HDD, Shelf Life, Warranty & AMC, Demo)",
        "15. BOQ / Specification Compliance",
    ]
    for line in docs:
        p = doc.add_paragraph()
        set_paragraph_format(p, align=WD_ALIGN_PARAGRAPH.LEFT, space_before=1, space_after=1, left=0.25)
        add_text(p, line, size=12)

    add_body(
        doc,
        "We request you to kindly consider our offer. Supporting experience, turnover, ISO 9001 and EMD "
        "documents shall be uploaded on GeM along with this compliance pack.",
        space_after=8,
    )
    add_signature_block(doc)


def build():
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    doc = Document()
    configure_section(doc.sections[0])

    style = doc.styles["Normal"]
    style.font.name = "Times New Roman"
    style.font.size = Pt(12)
    style._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")

    letter_cover(doc)
    add_page_break(doc)
    letter_terms(doc)
    add_page_break(doc)
    add_kyc_image_page(
        doc,
        "Copy of PAN Card",
        [ASSETS / "pan_card.png"],
        [4.4],
        with_signature=True,
    )
    add_page_break(doc)
    letter_bank(doc)
    add_page_break(doc)
    add_kyc_image_page(
        doc,
        "Copy of GSTIN – Registration Certificate",
        [ASSETS / "gst_1.png"],
        [6.3],
    )
    add_page_break(doc)
    add_kyc_image_page(
        doc,
        "Copy of GSTIN – Registration Certificate (contd.)",
        [ASSETS / "gst_2.png"],
        [6.3],
    )
    add_page_break(doc)
    add_kyc_image_page(
        doc,
        "Copy of GSTIN – Registration Certificate (contd.)",
        [ASSETS / "gst_3.png"],
        [6.3],
        with_signature=True,
    )
    add_page_break(doc)
    add_kyc_image_page(
        doc,
        "Udyam Registration Certificate",
        [ASSETS / "udyam_1.png"],
        [6.4],
    )
    add_page_break(doc)
    add_kyc_image_page(
        doc,
        "Udyam Registration Certificate (contd.)",
        [ASSETS / "udyam_2.png"],
        [6.4],
        with_signature=True,
    )
    add_page_break(doc)
    letter_nda(doc)
    add_page_break(doc)
    letter_atc(doc)
    add_page_break(doc)
    letter_oem(doc)
    add_page_break(doc)
    letter_malicious(doc)
    add_page_break(doc)
    letter_land_border(doc)
    add_page_break(doc)
    letter_financial(doc)
    add_page_break(doc)
    letter_mii(doc)
    add_page_break(doc)
    letter_escalation(doc)
    add_page_break(doc)
    letter_other_declarations(doc)
    add_page_break(doc)
    letter_boq(doc)

    doc.save(OUTPUT)
    print(f"Wrote {OUTPUT}")


if __name__ == "__main__":
    build()
