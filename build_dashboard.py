"""Build the Excel dashboard. Every number on it is a live formula."""
from collections import defaultdict
from datetime import date

from openpyxl import Workbook
from openpyxl.chart import BarChart, Reference
from openpyxl.chart.label import DataLabelList
from openpyxl.chart.shapes import GraphicalProperties
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.datavalidation import DataValidation

from run_analysis import ROOT, connect

FONT = "Arial"
INK, SOFT, BLUE, ORANGE = "191919", "666666", "257DE0", "F47230"
DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun"]
HOURS = list(range(11, 22))
db = connect()
wb = Workbook()
dash = wb.active
dash.title = "Dashboard"


def data_sheet(name, header, rows, formats, widths):
    ws = wb.create_sheet(name)
    ws.append(header)
    for r in rows:
        ws.append(r)
    for c in ws[1]:
        c.font = Font(name=FONT, bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor=INK)
    for row in ws.iter_rows(min_row=2):
        for c, f in zip(row, formats):
            c.font = Font(name=FONT, size=10)
            if f:
                c.number_format = f
    for i, w in enumerate(widths):
        ws.column_dimensions["ABCDEFGH"[i]].width = w
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions
    return ws


def split(d):
    d = date.fromisoformat(d)
    return d, MONTHS[d.month - 1], DAYS[d.weekday()]


orders = [(i, *split(d), h, p, s) for i, d, h, p, s in db.execute("""
    SELECT o.order_id, o.order_date, o.order_hour, o.party_size, SUM(oi.quantity * m.price)
    FROM orders o JOIN order_items oi USING (order_id) JOIN menu_items m USING (item_id)
    GROUP BY o.order_id ORDER BY o.order_id""")]
data_sheet("Orders", ["Order", "Date", "Month", "Weekday", "Hour", "Guests", "Sales"], orders,
           [None, "yyyy-mm-dd", None, None, None, None, "$#,##0.00"], [9, 12, 9, 10, 8, 9, 12])

items = defaultdict(int)
for d, name, qty in db.execute("""SELECT o.order_date, m.item_name, oi.quantity FROM order_items oi
                                  JOIN orders o USING (order_id) JOIN menu_items m USING (item_id)"""):
    items[split(d)[1], name] += qty
menu = {n: (c, p, u) for n, c, p, u in db.execute("SELECT item_name, category, price, unit_cost FROM menu_items")}
rows = [(m, n, menu[n][0], items[m, n], menu[n][1], menu[n][2]) for m in MONTHS for n in menu]
rows = [(*r, f"=D{i}*E{i}", f"=D{i}*(E{i}-F{i})") for i, r in enumerate(rows, 2)]
data_sheet("Items", ["Month", "Item", "Category", "Units", "Price", "Cost", "Sales", "Gross profit"], rows,
           [None, None, None, "#,##0", "$0.00", "$0.00", "$#,##0", "$#,##0"], [9, 22, 12, 9, 9, 9, 12, 14])

staff = [(*split(d), h, n) for d, h, n in db.execute("SELECT * FROM staffing ORDER BY 1, 2")]
data_sheet("Staffing", ["Date", "Month", "Weekday", "Hour", "Servers"], staff,
           ["yyyy-mm-dd", None, None, None, None], [12, 9, 10, 8, 9])

# ---- Dashboard ----
dash.sheet_view.showGridLines = False
for col, w in zip("ABCDEFGHIJKLMNOP", [2, 20, 13, 13, 13, 3] + [13] * 10):
    dash.column_dimensions[col].width = w


def put(ref, value, size=10, bold=False, color=INK, fmt=None, align=None):
    c = dash[ref]
    c.value = value
    c.font = Font(name=FONT, size=size, bold=bold, color=color)
    if fmt:
        c.number_format = fmt
    if align:
        c.alignment = Alignment(horizontal=align)
    return c


put("B2", "Hot Pot Restaurant Sales Dashboard", 18, True)
put("B3", "Made-up data for a fictional restaurant, January to June 2026", 10, color=SOFT)
put("B5", "Choose a month", 10, True)
sel = put("C5", "All", 11, True, "0000FF", align="center")
sel.fill = PatternFill("solid", fgColor="FFFF00")
dv = DataValidation(type="list", formula1='"All,' + ",".join(MONTHS) + '"', allow_blank=False)
dash.add_data_validation(dv)
dv.add("C5")
put("D5", "Click to filter", 9, color=SOFT)

M = 'IF($C$5="All","*",$C$5)'
n = len(orders) + 1
O = {k: f"Orders!${c}$2:${c}${n}" for k, c in dict(month="C", day="D", hour="E", guests="F", sales="G", date="B").items()}
ni, ns = len(rows) + 1, len(staff) + 1
I = {k: f"Items!${c}$2:${c}${ni}" for k, c in dict(month="A", item="B", sales="G", profit="H").items()}
S = {k: f"Staffing!${c}$2:${c}${ns}" for k, c in dict(month="B", day="C", hour="D", servers="E").items()}

kpis = [
    ("B", "Total sales", f"=SUMIFS({O['sales']},{O['month']},{M})", "$#,##0"),
    ("C", "Orders", f"=COUNTIFS({O['month']},{M})", "#,##0"),
    ("D", "Average order", "=IFERROR(B8/C8,0)", "$0.00"),
    ("E", "Sales per guest", f"=IFERROR(B8/SUMIFS({O['guests']},{O['month']},{M}),0)", "$0.00"),
]
for col, label, f, fmt in kpis:
    put(f"{col}7", label, 9, color=SOFT, align="left")
    put(f"{col}8", f, 15, True, fmt=fmt, align="left")
line = Side(style="thin", color="E7E7E7")


def table(row, title, header, body, fmts):
    put(f"B{row}", title, 12, True)
    for c, h in zip("BCDE", header):
        put(f"{c}{row+1}", h, 9, True, SOFT, align="left" if c == "B" else "right")
        dash[f"{c}{row+1}"].border = Border(bottom=line)
    for i, r in enumerate(body, row + 2):
        for c, v, f in zip("BCDE", r, fmts):
            put(f"{c}{i}", v.replace("#", str(i)) if isinstance(v, str) else v, fmt=f,
                align="left" if c == "B" else "right")
    return row + 2, row + 1 + len(body)


# Days open = staffing rows at 11 AM, because every open day has exactly one
d1, d2 = table(10, "Average sales by weekday", ["Day", "Days open", "Orders/day", "Sales/day"], [
    (d, f"=COUNTIFS({S['month']},{M},{S['day']},B#,{S['hour']},11)",
     f"=IFERROR(COUNTIFS({O['month']},{M},{O['day']},B#)/C#,0)",
     f"=IFERROR(SUMIFS({O['sales']},{O['month']},{M},{O['day']},B#)/C#,0)") for d in DAYS],
    [None, "0", "0.0", "$#,##0"])
h1, h2 = table(21, "Demand and staffing by hour", ["Hour", "Orders", "Server hours", "Orders/server"], [
    (h, f"=COUNTIFS({O['month']},{M},{O['hour']},B#)",
     f"=SUMIFS({S['servers']},{S['month']},{M},{S['hour']},B#)",
     "=IFERROR(C#/D#,0)") for h in HOURS], ['0":00"', "#,##0", "#,##0", "0.00"])
order = [r[0] for r in db.execute("""SELECT item_name FROM menu_items m JOIN order_items oi USING (item_id)
                                     GROUP BY item_id ORDER BY SUM(quantity*(price-unit_cost)) DESC""")]
i1, i2 = table(36, "Menu items by gross profit", ["Item", "Sales", "Gross profit", "Margin"], [
    (x, f"=SUMIFS({I['sales']},{I['month']},{M},{I['item']},B#)",
     f"=SUMIFS({I['profit']},{I['month']},{M},{I['item']},B#)",
     "=IFERROR(D#/C#,0)") for x in order], [None, "$#,##0", "$#,##0", "0.0%"])


def chart(kind, title, col, r1, r2, anchor, fmt, color, height):
    c = BarChart()
    c.type, c.style, c.gapWidth = kind, 10, 60
    c.add_data(Reference(dash, min_col=col, min_row=r1, max_row=r2))
    c.set_categories(Reference(dash, min_col=2, min_row=r1, max_row=r2))
    c.title, c.legend = title, None
    c.title.overlay = False
    c.roundedCorners = False
    c.x_axis.delete, c.y_axis.delete = False, True
    c.y_axis.majorGridlines = None
    c.y_axis.scaling.min = 0
    if kind == "bar":
        c.x_axis.scaling.orientation = "maxMin"
    s = c.series[0]
    s.graphicalProperties = GraphicalProperties(solidFill=color)
    s.dLbls = DataLabelList()
    s.dLbls.showVal, s.dLbls.numFmt = True, fmt
    for k in ("showSerName", "showCatName", "showLegendKey", "showPercent"):
        setattr(s.dLbls, k, False)
    c.width, c.height = 21, height
    dash.add_chart(c, anchor)


chart("col", "Average sales per day", 5, d1, d2, "G5", '$#,##0', BLUE, 7.5)
chart("col", "Orders per server hour, by hour of day", 5, h1, h2, "G21", "0.00", ORANGE, 7.5)
chart("bar", "Gross profit by menu item", 4, i1, i2, "G36", '$#,##0', BLUE, 9.5)
dash.page_setup.orientation = "landscape"
dash.page_setup.fitToWidth, dash.page_setup.fitToHeight = 1, 1
dash.sheet_properties.pageSetUpPr.fitToPage = True
wb.save(ROOT / "dashboard/sales_dashboard.xlsx")
print("Saved dashboard/sales_dashboard.xlsx")
