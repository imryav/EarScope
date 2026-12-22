EarScope Rev 4.0-JLCPCB (ESP32-C3-MINI-1-N4 + Dual OPA2376) — JLCPCB PCBA Order Guide
=======================================================================================
Board Size: 96.0 x 46.0 mm | 2 Layers | 1.6 mm FR-4 | 1 oz Copper | Single-Sided Top SMD

Files to upload to https://cart.jlcpcb.com/quote :
1. Gerber ZIP: EarScope_JLCPCB_Gerbers.zip
   - Layers: 2 | Thickness: 1.6mm | Surface Finish: LeadFree HASL (or ENIG) | Color: Green
2. Turn ON "PCB Assembly" -> Select "Economic PCBA" (Top Side Only, 2 or 5 pcs)
   - Upload BOM: EarScope_JLCPCB_BOM.csv
   - Upload CPL: EarScope_JLCPCB_CPL.csv
3. In JLCPCB 3D Component Placement Viewer, verify orientation of:
   - U5 (ESP32-C3-MINI-1-N4, C2838502): PCB antenna flush at bottom edge ("Antenna Area")
   - J2 (USB-C, C165948): receptacle opening flush at left board edge
   - U4 (AMS1117-3.3, C6186): large tab facing RIGHT (towards C18)
   - D2 (USBLC6-2SC6, C7519): Pin 1 at top-left
   - U1/U2 (OPA2376, C46316): U2 Pin 1 top-left, U1 Pin 1 bottom-right
   - J1 (PJ-320A, C2884926): jack opening flush at right edge (optional: uncheck J1 in JLCPCB
     if you prefer to hand-solder it yourself to save the ~.50 THT hand-soldering fee!)

ESP32-C3-MINI-1-N4 Firmware Pin Mapping:
- ADC Input (/ADC_IN):  GPIO3  (ADC1_CH3) — 1.65 V bias, 0..2.50 V calibrated range (12 dB atten)
- Green LED (/LED_GRN): GPIO10 (active-LOW)
- Red LED   (/LED_RED): GPIO0  (active-LOW)
- Native USB-C:         GPIO18 (D-) / GPIO19 (D+)
- BOOT button (SW2):    GPIO9  (hold BOOT + tap RST to force USB download mode)
- RST button  (SW1):    EN     (10k pull-up + 1uF RC delay)
