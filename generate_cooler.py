# -*- coding: utf-8 -*-
"""
GLACIERE BI-MODE — refroidisseur à bouteilles congelées, 100% imprimé PETG
Générateur paramétrique de STL (manifold3d + trimesh).

Architecture (empilage vertical, z vers le haut) :
  [04] buses 45° orientables (x4, emboîtées dans les ports)
  [01] base : sump condensats + piédestal bouteilles + 4 ports Ø40 + drain + pieds
  [02] anneau x2 (pièces identiques) : corps double paroi + lame d'emboîtement
  [03] couvercle : plenum + grille + fixation ventilo 120 mm (souffle vers le bas)

Mode forcé  : ventilo souffle l'air chaud sur les bouteilles -> air froid par les buses.
Mode passif : ventilo off, l'air froid dense draine par les buses basses,
              l'air chaud entre par l'ouverture du ventilo (thermosiphon inversé).

Toutes les cotes en mm. Modifier PAR puis relancer.
"""
import numpy as np, os, math
from manifold3d import Manifold
import trimesh

# ----------------------------- PARAMETRES -----------------------------------
PAR = dict(
    bottle_d      = 100.0,   # diamètre bouteille
    bottle_h      = 320.0,   # hauteur bouteille
    n_bottles     = 3,
    gap_bottles   = 14.0,    # espace air entre bouteilles
    gap_wall      = 10.0,    # espace air bouteille <-> paroi interne
    shell         = 2.0,     # épaisseur de chaque coque
    air_gap       = 8.0,     # lame d'air isolante entre coques
    n_ribs        = 6,       # nervures reliant les coques
    floor_t       = 3.5,
    h_base        = 55.0,    # hauteur intérieure de la base
    h_ring        = 150.0,   # hauteur d'un anneau
    h_skirt       = 40.0,    # jupe du couvercle (plenum)
    plate_t       = 4.0,     # plaque supérieure du couvercle
    pedestal_h    = 12.0,    # surélévation bouteilles au-dessus du sump
    port_d        = 40.0,    # Ø ports de sortie d'air
    n_ports       = 4,
    port_z        = 30.0,    # hauteur axe des ports
    fan_size      = 120.0,   # ventilo PC 120 mm
    fan_hole_pitch= 105.0,   # entraxe vis ventilo
    fan_screw_d   = 4.4,
    fan_aperture_d= 116.0,
    joint_h       = 8.0,     # hauteur lame d'emboîtement
    joint_clear   = 0.3,     # jeu radial d'emboîtement
    cap_t         = 3.0,     # couvercle annulaire au sommet de chaque section
    nozzle_wall   = 2.0,
    nozzle_clear  = 0.5,     # jeu buse/port (diam.)
    nozzle_len    = 32.0,    # longueur du bec après le coude 45°
    feet_h        = 12.0,    # pieds sous la base (garde au sol des buses)
    feet_r        = 12.0,
    SEG_BIG       = 256,
    SEG_SMALL     = 96,
)

# ------------------------- COTES DERIVEES ------------------------------------
P = PAR
pitch   = P['bottle_d'] + P['gap_bottles']                    # entraxe bouteilles
Rc      = pitch / math.sqrt(3.0)                              # rayon cercle des centres
R_cav   = Rc + P['bottle_d']/2 + P['gap_wall']                # rayon cavité interne
R_is    = R_cav + P['shell']                                  # ext. coque interne
R_os    = R_is + P['air_gap']                                 # int. coque externe
R_out   = R_os + P['shell']                                   # rayon extérieur
blade_r_out = R_cav - P['joint_clear']                        # lame d'emboîtement
blade_r_in  = blade_r_out - 2.0
bottle_angles = [90.0, 210.0, 330.0]
port_angles   = [45.0, 135.0, 225.0, 315.0]
drain_angle   = 0.0
SEG, SEGS = P['SEG_BIG'], P['SEG_SMALL']

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "stl")
os.makedirs(OUT, exist_ok=True)

def cyl(h, r, seg=SEG, r_top=None):
    return Manifold.cylinder(h, r, r if r_top is None else r_top, circular_segments=seg)

def tube(h, r_out, r_in, seg=SEG):
    return cyl(h, r_out, seg) - cyl(h+2, r_in, seg).translate([0,0,-1])

def box(x, y, z, center=True):
    return Manifold.cube([x,y,z], center)

def rotz(m, a): return m.rotate([0,0,a])

def ribs(h, z0):
    """nervures radiales dans la lame d'air"""
    out = None
    for k in range(P['n_ribs']):
        b = box(R_os - R_is + 2, 2.0, h, center=True)\
            .translate([(R_is+R_os)/2, 0, z0 + h/2])
        b = rotz(b, k*360.0/P['n_ribs'])
        out = b if out is None else out + b
    return out

def airgap_cutter(h, z0):
    return tube(h, R_os, R_is).translate([0,0,z0])

def joint_male(z_top):
    """couvercle annulaire (cap) + lame conique d'emboîtement au sommet d'une section"""
    cap   = tube(P['cap_t'], R_out, blade_r_in).translate([0,0,z_top])
    blade = (cyl(P['joint_h'], blade_r_out, SEG, r_top=blade_r_out-0.5)
             - cyl(P['joint_h']+2, blade_r_in, SEG).translate([0,0,-1]))\
             .translate([0,0,z_top + P['cap_t']])
    return cap + blade

def radial_teardrop_cutter(bore_r, r_from, r_to, z, angle):
    """perçage horizontal radial en goutte d'eau (imprimable sans support)"""
    L = r_to - r_from
    c = cyl(L, bore_r, SEGS).rotate([-90,0,0])          # axe +Y
    s = 2*bore_r/math.sqrt(2.0)
    d = box(s, L, s, center=True).rotate([0,45,0]).translate([0, L/2, 0])
    cut = (c + d).translate([0, r_from, z])
    return rotz(cut, angle - 90.0)

def radial_boss(boss_r, r_from, r_to, z, angle):
    b = cyl(r_to - r_from, boss_r, SEGS).rotate([-90,0,0]).translate([0, r_from, z])
    return rotz(b, angle - 90.0)

# =============================== [01] BASE ====================================
def make_base():
    h = P['h_base']; ft = P['floor_t']
    m = cyl(h, R_out)
    # bossages des ports (avant perçage)
    for a in port_angles:
        m = m + radial_boss(26.0, R_cav-6, R_out+8, P['port_z'], a)
    m = m + radial_boss(9.0, R_cav-4, R_out+5, 9.5, drain_angle)
    # cavité + lame d'air
    m = m - cyl(h+2, R_cav).translate([0,0,ft])
    m = m - airgap_cutter(h - ft, ft)
    m = m + ribs(h - ft, ft)
    # piédestal : moyeu + 3 rayons + 3 anneaux d'appui sous les bouteilles
    ped = cyl(P['pedestal_h'], 14.0, SEGS)
    for a in bottle_angles:
        ped = ped + rotz(box(130, 10, P['pedestal_h'], center=True)
                         .translate([65, 0, P['pedestal_h']/2]), a)
        cx, cy = Rc*math.cos(math.radians(a)), Rc*math.sin(math.radians(a))
        ped = ped + tube(P['pedestal_h'], 45.0, 34.0, SEGS).translate([cx, cy, 0])
    m = m + ped.translate([0,0,ft])
    # perçages : 4 ports goutte d'eau + drain
    for a in port_angles:
        m = m - radial_teardrop_cutter(P['port_d']/2, R_cav-20, R_out+15, P['port_z'], a)
    m = m - radial_teardrop_cutter(5.0, R_cav-20, R_out+12, 9.5, drain_angle)
    # emboîtement mâle au sommet
    m = m + joint_male(h)
    # 4 pieds (garde au sol pour les buses orientées vers le bas + drain accessible)
    for a in (0, 90, 180, 270):
        f = cyl(P['feet_h'], P['feet_r'], SEGS)\
            .translate([126.0, 0, -P['feet_h']])
        m = m + rotz(f, a)
    return m.translate([0, 0, P['feet_h']])   # bas de pièce à z=0 pour l'impression

# ============================ [02] ANNEAU (x2) ================================
def make_ring():
    h = P['h_ring']
    m = tube(h, R_out, R_cav)
    m = m - airgap_cutter(h+2, -1)
    m = m + ribs(h, 0)
    m = m + joint_male(h)
    return m

# ========================= [03] COUVERCLE VENTILO =============================
def make_lid():
    hs, pt = P['h_skirt'], P['plate_t']
    m = tube(hs, R_out, R_cav)
    m = m - airgap_cutter(hs+2, -1)
    m = m + ribs(hs, 0)
    # plaque supérieure + ouverture ventilo
    plate = cyl(pt, R_out) - cyl(pt+2, P['fan_aperture_d']/2).translate([0,0,-1])
    # grille : anneaux concentriques + croisillon + moyeu
    for r in (15, 27, 39, 51):
        plate = plate + tube(pt, r, r-3, SEGS)
    plate = plate + box(124, 4, pt, center=True).translate([0,0,pt/2])
    plate = plate + box(4, 124, pt, center=True).translate([0,0,pt/2])
    plate = plate + cyl(pt, 8, SEGS)
    # trous de vis ventilo (entraxe 105)
    o = P['fan_hole_pitch']/2
    for sx in (-1,1):
        for sy in (-1,1):
            plate = plate - cyl(pt+4, P['fan_screw_d']/2, 32).translate([sx*o, sy*o, -2])
    m = m + plate.translate([0,0,hs])
    # poignées
    for sx in (-1,1):
        m = m + box(34, 16, 12, center=True).translate([sx*(R_out-19), 0, hs+pt+6])
    return m

# ============================ [04] BUSE 45° ===================================
def make_nozzle():
    r_out = (P['port_d'] - P['nozzle_clear'])/2      # 19.75
    r_in  = r_out - P['nozzle_wall']
    L1, L2 = 34.0, P['nozzle_len']
    A  = cyl(L1, r_out, SEGS).rotate([-90,0,0])                       # axe +Y
    Ai = cyl(L1+4, r_in, SEGS).rotate([-90,0,0]).translate([0,-2,0])
    B  = cyl(L2, r_out, SEGS).rotate([-135,0,0]).translate([0,L1,0])  # coude 45° vers le bas
    Bi = cyl(L2+4, r_in, SEGS).rotate([-135,0,0]).translate([0,L1,0])
    noz = (A + B) - (Ai + Bi)
    noz = noz + tube(3.0, 24.0, r_in, SEGS).rotate([-90,0,0]).translate([0,24,0])  # collerette de butée
    return noz

# ===================== [05/06] BOUCHONS PORT & DRAIN ==========================
def make_port_cap():
    r = (P['port_d'] - P['nozzle_clear'])/2
    m = cyl(12, r, SEGS) + cyl(3, 24, SEGS).translate([0,0,12])
    m = m + box(30, 8, 8, center=True).translate([0,0,17])
    return m

def make_drain_plug():
    return cyl(12, 5.35, 48, r_top=4.65) + cyl(4, 9, 48).translate([0,0,12]) \
         + box(16, 5, 6, center=True).translate([0,0,18])

# ============================ EXPORT + CONTROLES ==============================
def export(m, name):
    mesh = m.to_mesh()
    tm = trimesh.Trimesh(np.asarray(mesh.vert_properties)[:, :3],
                         np.asarray(mesh.tri_verts), process=False)
    # NB: pas de merge_vertices/process — la sortie manifold est déjà watertight,
    # tout post-traitement trimesh peut la casser.
    path = os.path.join(OUT, name)
    tm.export(path)
    bb = tm.bounds; dims = bb[1]-bb[0]
    vol_cm3 = tm.volume/1000.0
    print(f"{name:32s} {dims[0]:6.1f} x {dims[1]:6.1f} x {dims[2]:6.1f} mm  "
          f"vol {vol_cm3:7.1f} cm3  ~{vol_cm3*1.27:5.0f} g  watertight={tm.is_watertight}")
    return tm

if __name__ == "__main__":
    print(f"Cavité Ø{2*R_cav:.1f} | Extérieur Ø{2*R_out:.1f} | entraxe bouteilles {pitch:.1f} (Rc {Rc:.1f})")
    assert 2*(R_out+8.2) <= 300, "dépasse le plateau 300x300 (bossages)"
    assert Rc + P['bottle_d']/2 + P['gap_wall'] <= R_cav + 0.01, "bouteilles trop serrées"

    export(make_base(),       '01_base.stl')
    export(make_ring(),       '02_anneau_x2.stl')
    export(make_lid(),        '03_couvercle_ventilo.stl')
    export(make_nozzle(),     '04_buse_45deg_x4.stl')
    export(make_port_cap(),   '05_bouchon_port.stl')
    export(make_drain_plug(), '06_bouchon_drain.stl')

    # ------- assemblage complet (visualisation uniquement) -------
    z_base_top = P['feet_h'] + P['h_base'] + P['cap_t']   # 70
    z_ring_step = P['h_ring'] + P['cap_t']                 # 153
    asm = make_base()
    asm = asm + make_ring().translate([0,0,z_base_top])
    asm = asm + make_ring().translate([0,0,z_base_top + z_ring_step])
    asm = asm + make_lid().translate([0,0,z_base_top + 2*z_ring_step])
    # buses insérées jusqu'à la collerette contre le bossage (insertion 24 mm)
    for a in port_angles:
        noz = make_nozzle().translate([0, R_out + 8 - 24, P['feet_h'] + P['port_z']])
        asm = asm + rotz(noz, a - 90.0)
    export(asm, 'assemblage_complet.stl')

    zt = z_base_top + 2*z_ring_step + P['h_skirt'] + P['plate_t']
    print(f"\nHauteur assemblée (sans ventilo) : {zt:.0f} mm ; avec ventilo : {zt+25:.0f} mm")
    print(f"Sommet bouteilles : {P['feet_h']+P['floor_t']+P['pedestal_h']+P['bottle_h']:.0f} mm ; "
          f"plafond plenum : {z_base_top + 2*z_ring_step + P['h_skirt']:.0f} mm")
    print(f"Section sortie totale : {P['n_ports']*math.pi*(P['port_d']/2)**2/100:.0f} cm2")
