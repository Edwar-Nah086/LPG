"""Character-specific original costume proportions and expressive face artwork.

All shapes are drawn locally, with a supersampled face for dialogue portraits.
The profiles are purely cosmetic: the combat engine never reads them.
"""
from functools import lru_cache
import pygame

# shoulder, chest, waist, hips, thigh, forearm, calf, neck widths (half-widths)
PROFILES = {
    "volt": (17, 19, 11, 18, 12, 7, 8, 5),      # athletic woman, racer silhouette
    "iron": (29, 28, 20, 21, 17, 13, 12, 10),  # broad muscular man, heavy forge plates
    "shade": (21, 19, 12, 13, 10, 8, 7, 6),    # tall slim man, tailored funerary coat
    "prism": (19, 21, 12, 20, 13, 8, 9, 6),    # athletic woman, ceremonial armour
}
PERSONAL_EXPRESSIONS = {"volt": "smirk", "iron": "stern", "shade": "smirk", "prism": "calm"}


def expression_for(f):
    if f.state == "ko":
        return "defeat"
    if f.state == "hit":
        return "pain"
    if f.state == "attack":
        return "rage" if f.move_key in {"heavy", "upper", "ultimate", "special"} else "focus"
    if f.state in {"guard", "dash", "jump"}:
        return "focus"
    return PERSONAL_EXPRESSIONS[f.spec.key]


def tint(color, factor):
    return tuple(max(0, min(255, int(c * factor))) for c in color)


@lru_cache(maxsize=128)
def _face(key, skin, accent, light, dark, expression, blink, scale):
    # 80x80 design grid. Face origin (40,40), matching the old rig's head joint.
    k = scale
    s = pygame.Surface((80*k, 80*k), pygame.SRCALPHA)
    ink = (17, 16, 29)
    shadow = tint(skin, .72)
    highlight = tuple(min(255, int(v*1.12+10)) for v in skin)
    def p(points, fill, outline=ink, width=1):
        pts = [(round(x*k), round(y*k)) for x,y in points]
        pygame.draw.polygon(s, fill, pts)
        if outline and width:
            pygame.draw.polygon(s, outline, pts, max(1, round(width*k)))
    def line(points, color, width=1):
        pygame.draw.lines(s, color, False, [(round(x*k),round(y*k)) for x,y in points], max(1,round(width*k)))
    def ellipse(rect, color, width=0):
        pygame.draw.ellipse(s,color,tuple(round(v*k) for v in rect),round(width*k))
    def circle(x,y,r,color,width=0):
        pygame.draw.circle(s,color,(round(x*k),round(y*k)),round(r*k),round(width*k))

    # Silhouette / headwear behind skin.
    if key == "volt":
        hair, gleam = (23,39,72), (88,156,209)
        p([(20,21),(29,12),(47,14),(54,25),(51,43),(33,52),(18,44),(15,30)],hair)
        p([(20,36),(10,42),(8,55),(18,69),(24,62),(21,48),(29,42)],hair)
        line([(17,44),(13,53),(19,64)],gleam,2)
        for y in (47,54,61):
            line([(13,y),(20,y+2)],light,1.2)
    elif key == "iron":
        hair, gleam = (57,29,24),(158,86,47)
        p([(15,24),(24,12),(52,13),(64,24),(61,50),(50,59),(22,56),(12,41)],dark)
        # furnace crown, exposed face; two massive side plates
        p([(15,29),(11,13),(23,20),(30,9),(50,11),(58,22),(67,14),(65,32),(53,29),(24,29)],accent)
        p([(21,18),(30,14),(49,15),(55,21),(47,24),(28,23)],tint(accent,1.4),None)
        line([(31,14),(49,15)],light,2)
    elif key == "shade":
        hair, gleam = (31,23,43),(141,109,177)
        p([(11,41),(16,24),(23,12),(39,6),(58,16),(68,35),(61,56),(47,63),(19,59)],dark)
        p([(16,40),(23,23),(39,12),(56,23),(60,39),(51,54),(23,53)],(26,21,49))
        line([(17,41),(23,23),(38,12),(55,23)],gleam,1.7)
        line([(15,47),(21,54),(25,57)],accent,2)
    else:
        hair, gleam = (107,65,29),(240,193,102)
        p([(18,24),(30,11),(47,10),(59,24),(62,41),(57,60),(50,68),(43,54),(28,67),(15,60),(17,43)],hair)
        p([(18,31),(13,44),(15,63),(23,70),(27,62),(23,45)],tint(hair,1.45))
        p([(53,31),(61,42),(63,59),(57,68),(51,64),(55,48)],gleam)
        for ox in (17,57):
            line([(ox,43),(ox+1,55),(ox+3,63)],(252,217,137),1.2)

    # Different jaw/cheek shapes, not a palette-swapped head.
    if key == "iron":
        outline = [(24,24),(46,22),(56,31),(57,46),(49,57),(34,59),(22,50),(20,35)]
    elif key == "shade":
        outline = [(26,23),(45,21),(53,29),(55,42),(48,53),(36,56),(25,49),(21,34)]
    elif key == "prism":
        outline = [(24,24),(44,20),(53,28),(55,42),(49,52),(40,57),(28,52),(21,39)]
    else:
        outline = [(23,25),(43,20),(53,28),(54,41),(47,52),(39,56),(27,50),(20,39)]
    p(outline,skin)
    # ear, shadows and sculpted cheek
    ellipse((18,34,8,12),shadow)
    line([(21,37),(23,40),(21,43)],highlight,1)
    p([(24,29),(29,25),(30,39),(35,48),(40,56),(27,50),(21,39)],shadow,None)
    p([(32,29),(43,25),(50,30),(45,33),(35,34)],highlight,None)
    p([(43,38),(47,42),(44,45),(40,43)],shadow,None)
    line([(44,37),(48,42),(44,44)],tint(skin,.59),.9)
    line([(32,47),(36,49)],highlight,1)

    # Expressive eyes: moving eyebrows change the silhouette and readable emotion.
    angry=expression in ("rage","focus","stern")
    hurt=expression in ("pain","defeat")
    happy=expression in ("smirk","victory","talk")
    brow=(41,24,32) if key!="iron" else (57,26,22)
    iris={"volt":(20,179,219),"iron":(225,114,43),"shade":(173,105,249),"prism":(226,180,60)}[key]
    for ex,ey,ew in ((29,35,9),(43,34,9)):
        slope = (2 if ex<35 else -2) if angry else (-2 if ex<35 else 2) if hurt else 0
        line([(ex-1,ey-4-slope),(ex+4,ey-5),(ex+ew,ey-3+slope)],brow,2)
        if blink or expression=="defeat":
            line([(ex,ey),(ex+4,ey+2),(ex+ew,ey)],ink,1.7)
        else:
            eh=2.5 if angry else 4.5 if expression=="pain" else 3.5
            p([(ex,ey),(ex+ew*.55,ey-eh),(ex+ew,ey),(ex+ew*.5,ey+eh*.64)],(253,239,225),ink,.7)
            ellipse((ex+ew*.49,ey-eh*.68,3.8,eh*1.4),iris)
            ellipse((ex+ew*.67,ey-eh*.42,1.7,eh*.89),ink)
            circle(ex+ew*.68,ey-eh*.48,.55,(255,255,242))
            if key in ("volt","prism"):
                line([(ex+ew-2,ey),(ex+ew+1,ey-1.6)],ink,1.2)
    # Mouth and jaw; open shapes for talking/attack, crooked smile otherwise.
    lip=(111,45,55) if key in ("volt","prism") else tint(skin,.48)
    if expression in ("rage","pain","talk"):
        mouth=[(34,47),(40,45.5),(47,46.5),(44,51.7),(37,51),(34,49)]
        if expression=="pain":
            mouth=[(34,49),(38,46),(43,45.8),(48,48),(44,51),(37,51)]
        p(mouth,(45,19,30),lip,.8)
        line([(37,47.4),(44,47.2)],(249,224,204),1.5)
    elif happy:
        line([(34,46.8),(39,49),(45,48),(49,44.9)],lip,1.7)
        line([(37,47.6),(44,47.1)],(249,224,204),.9)
    else:
        line([(35,48),(41,47),(47,48)],lip,1.4)
    line([(38,53),(43,52)],highlight,.8)

    # Foreground face signature, hair, ornaments.
    if key=="volt":
        p([(18,33),(17,26),(25,16),(39,15),(55,19),(50,27),(42,23),(35,31),(29,28),(24,38)],hair)
        p([(20,27),(28,16),(38,16),(28,23),(25,30)],gleam,None)
        line([(32,20),(43,18),(51,21)],light,1.8)
        p([(18,30),(24,34),(22,45),(17,47),(13,41),(14,33)],dark)
        line([(16,34),(20,35),(19,41),(16,43)],light,1.4)
        line([(47,41),(44,45),(48,45),(45,48)],accent,1)
        circle(23,45,1.5,light)
    elif key=="iron":
        p([(16,27),(25,22),(32,19),(49,20),(57,27),(53,31),(47,26),(30,26),(23,34)],hair)
        p([(16,30),(23,30),(25,46),(31,54),(25,57),(15,48)],dark)
        p([(56,29),(62,27),(63,47),(56,55),(49,56),(53,44)],accent)
        line([(17,33),(20,46),(25,51)],light,1.3)
        p([(27,48),(34,52),(40,53),(47,51),(53,46),(49,56),(40,60),(32,58)],hair)
        line([(31,54),(40,57),(48,53)],gleam,1)
        # scar across brow and cheek, grease and rivets
        line([(33,28),(31,32),(34,37),(31,40)],(104,49,40),1.2)
        for x,y in ((18,35),(19,45),(60,34),(58,47)):circle(x,y,1.4,light)
    elif key=="shade":
        p([(23,25),(32,17),(45,17),(53,24),(48,29),(44,24),(37,31),(31,26),(25,37)],hair)
        line([(26,24),(36,20),(46,21)],gleam,1.3)
        p([(16,29),(22,26),(24,45),(31,55),(24,61),(17,51)],dark)
        p([(56,27),(61,34),(62,48),(55,57),(49,60),(50,50),(55,43)],dark)
        line([(21,46),(25,54)],light,1.2)
        # Mask is split at the jaw, leaving eyes, brows and mouth visible.
        p([(22,43),(26,47),(30,53),(36,56),(31,60),(21,53)],(187,176,192))
        line([(26,48),(25,52),(30,56)],(101,88,142),.9)
        line([(44,38),(46,44),(43,46)],accent,1.1)
        circle(20,38,1.6,light)
    else:
        p([(17,34),(20,22),(32,15),(44,13),(55,22),(56,34),(50,29),(46,24),(37,25),(26,33),(23,40)],hair)
        p([(20,26),(31,17),(43,14),(53,23),(45,21),(36,23),(26,30)],gleam,None)
        p([(24,23),(32,15),(35,19),(41,11),(45,20),(53,20),(48,28),(39,25),(31,29)],(226,191,99))
        p([(36,21),(41,16),(45,21),(40,26)],light,ink,.7)
        line([(25,25),(32,20),(36,21)],(255,243,195),1.1)
        circle(22,45,2.4,(230,185,73))
        circle(22,45,1.1,light)
        line([(50,41),(51,45),(48,48)],(238,188,85),1.1)
    return s


def face_surface(spec, expression, blink=False, scale=2):
    return _face(spec.key, spec.skin, spec.color, spec.light_color, spec.dark_color,
                 expression, bool(blink), scale)


def draw_head(target, spec, center, expression, tick, size=58, facing=1):
    """Paint the face at combat size or close-up resolution (same design)."""
    blink=(tick + 23*list(PROFILES).index(spec.key))%181 < 5 and expression not in {"pain","rage","defeat"}
    source=face_surface(spec,expression,blink,3)
    image=pygame.transform.smoothscale(source,(size,size))
    if facing<0:
        image=pygame.transform.flip(image,True,False)
    target.blit(image,(round(center[0]-size/2),round(center[1]-size/2)))
