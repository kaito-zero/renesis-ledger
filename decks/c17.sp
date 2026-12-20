* c17.sp -- Renesis --spice-gen deck
* circuit: c17   technology: tgate_sky130   gates: 2
* STRUCTURE is exact: one instance per pass device, mirroring the
* Verilog writer and the energy model's device count.  ENERGY from
* this deck is NOT the tool's figure until you replace the stub
* models below with characterized PDK models.
*
* ---------------------------------------------------------------- STUB
* DEVICE MODELS ARE STUBS.  Level-1 MOSFETs sized so that R_on and the
* per-device capacitance are of the family's order; REPLACE with your
* characterized PDK models before drawing any energy conclusion from
* this deck.  The tool's own energy figures do not come from SPICE.
.model NSTUB NMOS (LEVEL=1 VTO=0.3  KP=200u LAMBDA=0.01 CGSO=0.5n CGDO=0.5n)
.model PSTUB PMOS (LEVEL=1 VTO=-0.3 KP=100u LAMBDA=0.01 CGSO=0.5n CGDO=0.5n)
* --------------------------------------------------------------------

* transmission gate: conducts a<->b when t=1 (dual rail: f = NOT t)
.subckt RNS_TG a b t f
MN a t b 0    NSTUB W=2u  L=0.18u
MP a f b VDDB PSTUB W=4u  L=0.18u
.ends

VPHI0 PHI0 0 PWL(0n 0 10n 1.8 20n 1.8 30n 0 40n 0 50n 1.8 60n 1.8 70n 0)
VPHI1 PHI1 0 PWL(0n 0 10n 0 20n 1.8 30n 1.8 40n 0 50n 0 60n 1.8 70n 1.8 80n 0)
VPHI2 PHI2 0 PWL(0n 0 20n 0 30n 1.8 40n 1.8 50n 0 60n 0 70n 1.8 80n 1.8 90n 0)
VPHI3 PHI3 0 PWL(0n 0 30n 0 40n 1.8 50n 1.8 60n 0 70n 0 80n 1.8 90n 1.8 100n 0)
VDDB VDDB 0 1.8   ; pMOS bulk
V1gat_T 1gat_T 0 0
V1gat_F 1gat_F 0 1.8
V2gat_T 2gat_T 0 1.8
V2gat_F 2gat_F 0 0
V3gat_T 3gat_T 0 0
V3gat_F 3gat_F 0 1.8
V6gat_T 6gat_T 0 1.8
V6gat_F 6gat_F 0 0
V7gat_T 7gat_T 0 0
V7gat_F 7gat_F 0 1.8

* ---- node 22gat (phase 0)
X1 PHI0 n_22gat_p_s_1 1gat_T 1gat_F RNS_TG
X2 n_22gat_p_s_1 22gat_T 3gat_T 3gat_F RNS_TG
X3 PHI0 n_22gat_p_s_2 2gat_T 2gat_F RNS_TG
X4 n_22gat_p_s_2 22gat_T 3gat_F 3gat_T RNS_TG
X5 n_22gat_p_s_2 22gat_T 6gat_F 6gat_T RNS_TG
X6 PHI0 n_22gat_n_s_3 1gat_F 1gat_T RNS_TG
X7 PHI0 n_22gat_n_s_3 3gat_F 3gat_T RNS_TG
X8 n_22gat_n_s_3 22gat_F 2gat_F 2gat_T RNS_TG
X9 n_22gat_n_s_3 n_22gat_n_s_4 3gat_T 3gat_F RNS_TG
X10 n_22gat_n_s_4 22gat_F 6gat_T 6gat_F RNS_TG
* ---- node 23gat (phase 0)
X11 PHI0 n_23gat_p_s_5 2gat_T 2gat_F RNS_TG
X12 n_23gat_p_s_5 23gat_T 3gat_F 3gat_T RNS_TG
X13 n_23gat_p_s_5 23gat_T 6gat_F 6gat_T RNS_TG
X14 PHI0 n_23gat_p_s_6 3gat_F 3gat_T RNS_TG
X15 PHI0 n_23gat_p_s_6 6gat_F 6gat_T RNS_TG
X16 n_23gat_p_s_6 23gat_T 7gat_T 7gat_F RNS_TG
X17 PHI0 n_23gat_n_s_7 2gat_F 2gat_T RNS_TG
X18 PHI0 n_23gat_n_s_8 3gat_T 3gat_F RNS_TG
X19 n_23gat_n_s_8 n_23gat_n_s_7 6gat_T 6gat_F RNS_TG
X20 n_23gat_n_s_7 n_23gat_n_s_9 3gat_T 3gat_F RNS_TG
X21 n_23gat_n_s_9 23gat_F 6gat_T 6gat_F RNS_TG
X22 n_23gat_n_s_7 23gat_F 7gat_F 7gat_T RNS_TG

RB1 22gat_T 0 1G
RB2 22gat_F 0 1G
RB3 23gat_T 0 1G
RB4 23gat_F 0 1G

* primary outputs: 22gat_T/22gat_F 23gat_T/23gat_F
.tran 0.05n 320n
.control
run
set wr_vecnames
wrdata c17_po.txt v(22gat_T) v(22gat_F) v(23gat_T) v(23gat_F)
quit
.endc
.end
