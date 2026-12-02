"""Generate independent PDFs used as original evidence for renderer tests."""
from pathlib import Path
import random

from reportlab.lib import colors
from reportlab.pdfgen import canvas


ROOT = Path(__file__).resolve().parent
PAGE = (680, 320)


def words(pdf, x, y, label, size=13):
    pdf.setFont('Helvetica', size)
    pdf.drawString(x, PAGE[1]-y, label)


def box(pdf, x, y, width, height, label):
    pdf.rect(x, PAGE[1]-y-height, width, height)
    pdf.setFont('Helvetica', 13)
    pdf.drawCentredString(x+width/2, PAGE[1]-y-height/2-4, label)


def wire(pdf, *points, arrow=False):
    for (x1,y1),(x2,y2) in zip(points,points[1:]):
        pdf.line(x1,PAGE[1]-y1,x2,PAGE[1]-y2)
    if arrow:
        x, y = points[-1]
        pdf.line(x-9, PAGE[1]-y+4, x, PAGE[1]-y)
        pdf.line(x-9, PAGE[1]-y-4, x, PAGE[1]-y)


def charts(pdf, exact):
    values = (-2.5, 7.5, 12) if exact else (-2.2, 7.8, 11.25)
    words(pdf, 32, 20, 'Voltage (V)')
    y_zero = 190
    pdf.line(70, 267, 70, 90)
    for value in (-5, 0, 5, 10, 15):
        y = y_zero - value * 9
        words(pdf, 43, y+4, str(value), 10)
        pdf.setStrokeColor(colors.lightgrey)
        wire(pdf, (70,y),(630,y))
        pdf.setStrokeColor(colors.black)
    for x, label, value in zip((170,330,490), 'ABC', values):
        pdf.setFillColor(colors.HexColor('#3779a2'))
        pdf.rect(x, PAGE[1]-y_zero+min(0,value*9), 57, abs(value)*9, stroke=0, fill=1)
        pdf.setFillColor(colors.black)
        words(pdf,x+22,254,label)
    words(pdf, 323, 275, 'Run')
    words(pdf, 44, 296, 'MTR-07')
    if exact:
        words(pdf, 134, 296, 'Source values: A -2.5 V   B 7.5 V   C 12 V')
    pdf.showPage()


def main():
    pdf = canvas.Canvas(str(ROOT/'synthetic-diagrams.pdf'), pagesize=PAGE, invariant=True)
    words(pdf,25,24,'Inspection decision')
    box(pdf,35,112,112,52,'Read meter')
    p = pdf.beginPath()
    p.moveTo(230,182)
    for x,y in ((302.5,224),(375,182),(302.5,140)):
        p.lineTo(x,y)
    p.close()
    pdf.drawPath(p)
    words(pdf,266,142,'Within limit?')
    box(pdf,510,34,112,52,'Log reading')
    box(pdf,510,196,112,52,'Notify operator')
    wire(pdf,(147,138),(230,138),arrow=True)
    wire(pdf,(375,138),(430,138),(430,60),(510,60),arrow=True)
    wire(pdf,(302.5,180),(302.5,222),(510,222),arrow=True)
    words(pdf,445,50,'Yes')
    words(pdf,406,212,'No')
    pdf.showPage()

    words(pdf,25,24,'Link between zones')
    box(pdf,20,45,335,165,'')
    box(pdf,483,45,172,165,'')
    words(pdf,29,66,'Field')
    words(pdf,492,66,'Office')
    box(pdf,45,100,112,52,'MTR-07')
    box(pdf,215,100,112,52,'EDC-01')
    box(pdf,509,100,112,52,'Review desk')
    wire(pdf,(157,126),(215,126),arrow=True)
    wire(pdf,(327,126),(509,126),arrow=True)
    words(pdf,381,116,'Read only')
    pdf.showPage()

    box(pdf,20,105,112,52,'A1')
    box(pdf,530,105,112,52,'B1')
    box(pdf,260,12,112,52,'C1')
    box(pdf,260,205,112,52,'D1')
    wire(pdf,(132,131),(530,131))
    wire(pdf,(316,64),(316,205))
    pdf.setDash(4,4)
    wire(pdf,(76,157),(76,250),(157,250))
    pdf.setDash()
    pdf.setFillColor(colors.lightgrey)
    pdf.rect(151,59,19,22,fill=1,stroke=0)
    pdf.setFillColor(colors.black)
    pdf.showPage()

    charts(pdf, True)
    charts(pdf, False)
    words(pdf, 32, 26, 'Synthetic raster texture for unsupported classification')
    rng = random.Random(19)
    for y in range(26):
        for x in range(48):
            pdf.setFillGray(rng.uniform(.3, .85))
            pdf.rect(70+11*x,25+9*y,11,9,fill=1,stroke=0)
    pdf.showPage()
    pdf.save()

    pdf = canvas.Canvas(str(ROOT/'synthetic-no-figures.pdf'), pagesize=PAGE, invariant=True)
    words(pdf,32,24,'Text-only control')
    words(pdf,32,54,'Circuit R7 remained idle for 20 s.')
    pdf.save()


if __name__ == '__main__':
    main()
