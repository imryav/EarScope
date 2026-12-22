# EarScope enclosure generator for Autodesk Fusion 360 (Python API).
# Board data taken from hardware_pcb/EarScope_XIAO_RA4M1/EarScope_XIAO_RA4M1.kicad_pcb (Rev 2.4)
#   Outline 64.0 x 28.0 mm, no mounting holes (0.5 mm copper-to-edge clearance)
#   A1 XIAO RA4M1 centered at (10.04, 14.00), rot=180:
#     - XIAO PCB overhangs left PCB edge (x=0) by 0.50 mm (cleared by CLR_LEFT=0.80 mm)
#     - USB-C overhangs left PCB edge (x=0) by 2.50 mm, centre y=14.00
#     - BOOT button (K2): (19.25, 9.92) | RESET button (K1): (19.25, 18.05) [official Seeed CAD]
#     - Onboard RGB LED (RGB1): (19.20, 14.00) [top lid light-pipe/window]
#   J1 PJ-320A AUX: opening on right edge (x=64.0), centre y=12.00
#   LED2 (9.00, 13.80) & LED1 (13.50, 13.80) on B.Cu (bottom side, facing Base floor)
# KiCad Y points down; here Fusion Y = PCB_H - KiCad Y.
# All values in mm. Edit, then re-run. Heights marked VERIFY should be
# measured on the real parts with calipers.

import adsk.core, adsk.fusion, traceback

# ---------------- parameters (mm) ----------------
PCB_W, PCB_H, PCB_T = 64.0, 28.0, 1.6
CLR       = 0.4    # gap PCB edge <-> inner wall (top, bottom, right)
CLR_LEFT  = 0.8    # extra left clearance for 0.50 mm XIAO PCB overhang past x=0
WALL      = 2.0
FLOOR     = 2.0
STANDOFF  = 2.0    # floor top -> PCB bottom (clears 0.85 mm 0805 LEDs on B.Cu)
PARTS_H   = 6.0    # tallest part above PCB top (J1 ~5 mm)  VERIFY
TOP_GAP   = 0.5
LID_T     = 1.6
LIP_H     = 2.0    # lid lip depth into base
LIP_W     = 1.2    # lid lip thickness
LIP_CLR   = 0.2    # lip <-> inner wall fit gap

USB_Y_K   = 14.00          # KiCad Y of USB-C centre (A1 center Y)
USB_W     = 9.6            # opening width  (receptacle 8.94 + tolerance)
USB_HGT   = 4.4            # opening height (receptacle 3.26 + tolerance)
USB_Z     = 1.9            # USB centre above PCB top (XIAO total 3.5 mm)  VERIFY

AUX_Y_K   = 12.00          # KiCad Y of jack centre
AUX_D     = 7.0            # opening dia (PJ-320A nose D5.6 + print tolerance)
AUX_Z     = 2.5            # jack centre above PCB top (PJ320 datasheet: body 6x5, nose D5.6)

LEDS_K    = [(9.00, 13.80), (13.50, 13.80)]  # B.Cu 0805 LEDs (LED2, LED1) under XIAO
LED_D     = 2.0            # base-floor window / light-pipe dia

# XIAO RA4M1 Top-side Buttons & Onboard RGB LED (from Seeed official CAD, rot=180 at A1=(10.04, 14.00))
BOOT_BTN_K  = (19.25,  9.92)   # K2 BOOT tactile button -> lid access hole
RESET_BTN_K = (19.25, 18.05)   # K1 RESET tactile button -> lid access hole
BTN_HOLE_D  = 2.6              # pin/stylus/plunger access dia through lid
XIAO_RGB_K  = (19.20, 14.00)   # Onboard WS2812 RGB LED -> lid light-pipe window
XIAO_LED_D  = 2.0              # lid light-pipe / viewing hole dia

STANDOFF_D     = 2.6
STANDOFF_INSET = 2.0       # from PCB corner (sits cleanly on bare B.Cu corners)
# --------------------------------------------------

def cm(v): return v / 10.0          # Fusion API works in cm
def fy(yk): return PCB_H - yk       # KiCad Y -> Fusion Y

tb = adsk.fusion.TemporaryBRepManager.get()
P = adsk.core.Point3D.create
V = adsk.core.Vector3D.create

def box(x0, y0, z0, x1, y1, z1):
    c = P(cm((x0 + x1) / 2), cm((y0 + y1) / 2), cm((z0 + z1) / 2))
    obb = adsk.core.OrientedBoundingBox3D.create(
        c, V(1, 0, 0), V(0, 1, 0),
        cm(abs(x1 - x0)), cm(abs(y1 - y0)), cm(abs(z1 - z0)))
    return tb.createBox(obb)

def cyl(p1, p2, d):
    r = cm(d / 2)
    return tb.createCylinderOrCone(P(*map(cm, p1)), r, P(*map(cm, p2)), r)

def cut(t, tool):   tb.booleanOperation(t, tool, adsk.fusion.BooleanTypes.DifferenceBooleanType)
def union(t, tool): tb.booleanOperation(t, tool, adsk.fusion.BooleanTypes.UnionBooleanType)

def run(context):
    ui = None
    try:
        app = adsk.core.Application.get()
        ui = app.userInterface
        doc = app.documents.add(adsk.core.DocumentTypes.FusionDesignDocumentType)
        design = adsk.fusion.Design.cast(app.activeProduct)
        design.designType = adsk.fusion.DesignTypes.DirectDesignType
        root = design.rootComponent

        # derived geometry
        ix0, iy0 = -CLR_LEFT, -CLR
        ix1, iy1 = PCB_W + CLR, PCB_H + CLR
        ox0, oy0 = ix0 - WALL, iy0 - WALL
        ox1, oy1 = ix1 + WALL, iy1 + WALL
        pcb_bot = FLOOR + STANDOFF
        pcb_top = pcb_bot + PCB_T
        base_top = pcb_top + PARTS_H + TOP_GAP

        # ---------- BASE ----------
        base = box(ox0, oy0, 0, ox1, oy1, base_top)
        cut(base, box(ix0, iy0, FLOOR, ix1, iy1, base_top + 1))
        for sx, sy in [(STANDOFF_INSET, STANDOFF_INSET),
                       (PCB_W - STANDOFF_INSET, STANDOFF_INSET),
                       (STANDOFF_INSET, PCB_H - STANDOFF_INSET),
                       (PCB_W - STANDOFF_INSET, PCB_H - STANDOFF_INSET)]:
            union(base, cyl((sx, sy, FLOOR - 0.1), (sx, sy, pcb_bot), STANDOFF_D))
        # USB-C opening, left wall
        uy, uz = fy(USB_Y_K), pcb_top + USB_Z
        cut(base, box(ox0 - 1, uy - USB_W / 2, uz - USB_HGT / 2,
                      ix0 + 1, uy + USB_W / 2, uz + USB_HGT / 2))
        # AUX opening, right wall
        ay, az = fy(AUX_Y_K), pcb_top + AUX_Z
        cut(base, cyl((ix1 - 1, ay, az), (ox1 + 1, ay, az), AUX_D))
        # B.Cu LED windows through Base floor (seamless face when inverted)
        for lxk, lyk in LEDS_K:
            x, y = lxk, fy(lyk)
            cut(base, cyl((x, y, -1), (x, y, FLOOR + 1), LED_D))

        # ---------- LID ----------
        lid = box(ox0, oy0, base_top, ox1, oy1, base_top + LID_T)
        lx0, ly0 = ix0 + LIP_CLR, iy0 + LIP_CLR
        lx1, ly1 = ix1 - LIP_CLR, iy1 - LIP_CLR
        lip = box(lx0, ly0, base_top - LIP_H, lx1, ly1, base_top + 0.01)
        cut(lip, box(lx0 + LIP_W, ly0 + LIP_W, base_top - LIP_H - 1,
                     lx1 - LIP_W, ly1 - LIP_W, base_top + 1))
        union(lid, lip)

        # BOOT & RESET button access holes through Lid (directly above XIAO K2 & K1)
        for bxk, byk in [BOOT_BTN_K, RESET_BTN_K]:
            bx, by = bxk, fy(byk)
            cut(lid, cyl((bx, by, base_top - LIP_H - 1), (bx, by, base_top + LID_T + 1), BTN_HOLE_D))

        # Onboard XIAO RGB LED viewing / light-pipe hole through Lid
        rx, ry = XIAO_RGB_K[0], fy(XIAO_RGB_K[1])
        cut(lid, cyl((rx, ry, base_top - 1), (rx, ry, base_top + LID_T + 1), XIAO_LED_D))

        # ---------- PCB reference (for fit check) ----------
        pcb = box(0, 0, pcb_bot, PCB_W, PCB_H, pcb_top)

        for name, body in [("Base", base), ("Lid", lid), ("PCB_ref", pcb)]:
            occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
            occ.component.name = name
            occ.component.bRepBodies.add(body).name = name

        ui.messageBox(
            "EarScope Rev 2.3 enclosure created.\n"
            f"Outer: {ox1-ox0:.1f} x {oy1-oy0:.1f} x {base_top+LID_T:.1f} mm\n"
            "Includes USB-C, AUX, B.Cu LED windows, Lid BOOT/RESET access & XIAO RGB light-pipe.\n"
            "Lid is in assembled position - hide it to see inside.")
    except:
        if ui:
            ui.messageBox("Failed:\n{}".format(traceback.format_exc()))
