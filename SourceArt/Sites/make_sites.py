# Unreal editor script: builds the construction-site levels from Lvl_BuildTest.
# Usage from UEMCP ue_python:  exec(open('G:/Overbuild/Overbuilder/SourceArt/Sites/make_sites.py').read()); make_site('City_1')
# Each site = copy of Lvl_BuildTest (player start, crates, ClientDemand, RoomManager, BP_Ground)
#   + its district backdrop mesh (SourceArt/Sites/sitegen.py), a tinted plot floor 40 x 40 m,
#   invisible walls around the plot, the client order row, and district lighting.
import unreal

# DT_Levels row -> (mesh district key, plot grid key, variant)
SITES = {'City_1': ('City', 1), 'City_2': ('City', 2), 'Forest_1': ('Forest', 1), 'Forest_2': ('Forest', 2),
         'Foundry_1': ('Steam', 1), 'Foundry_2': ('Steam', 2), 'Neon_1': ('Cyber', 1), 'Neon_2': ('Cyber', 2),
         'Mirage_1': ('Resort', 1), 'Mirage_2': ('Resort', 2)}

# sun: pitch, yaw, intensity (lux), temperature K;  night: sun under the horizon + a dim moon
# fog: density, height falloff, inscattering colour, volumetric;  exposure: fixed EV100 or None
LIGHT = {
    'City_1': dict(sun=(-42, -35, 7.0, 6000), sky=1.0, fog=(0.012, 0.2, (0.45, 0.55, 0.7), False), clouds=True),
    'City_2': dict(sun=(-9, 160, 6.0, 3700), sky=0.9, fog=(0.02, 0.2, (0.75, 0.5, 0.35), False), clouds=True),
    'Forest_1': dict(sun=(-26, 55, 6.0, 5600), sky=1.0, fog=(0.035, 0.25, (0.45, 0.6, 0.55), True), clouds=True),
    'Forest_2': dict(sun=(-13, -125, 5.0, 3500), sky=0.9, fog=(0.035, 0.25, (0.8, 0.5, 0.3), True), clouds=True),
    'Foundry_1': dict(sun=(-17, 30, 5.0, 3200), sky=0.8, fog=(0.06, 0.2, (0.7, 0.42, 0.2), True), clouds=True),
    'Foundry_2': dict(sun=(-6, -150, 3.5, 2700), sky=0.6, fog=(0.08, 0.2, (0.5, 0.28, 0.15), True), clouds=True),
    'Neon_1': dict(sun=(25, 0, 0.0, 6500), moon=(-55, 40, 0.35, 9500), sky=0.6, fog=(0.045, 0.2, (0.22, 0.05, 0.4), True),
                   clouds=False, ev=0.5),
    'Neon_2': dict(sun=(25, 0, 0.0, 6500), moon=(-55, -60, 0.35, 9500), sky=0.6, fog=(0.045, 0.2, (0.03, 0.18, 0.3), True),
                   clouds=False, ev=0.5),
    'Mirage_1': dict(sun=(3, -90, 6.0, 4500), moon=(-60, 120, 0.3, 9000), sky=1.0, fog=(0.025, 0.2, (0.45, 0.2, 0.5), True),
                     clouds=False, ev=1.0),
    'Mirage_2': dict(sun=(15, 0, 0.0, 6500), moon=(-50, 20, 0.35, 9000), sky=0.7, fog=(0.03, 0.2, (0.3, 0.12, 0.45), True),
                     clouds=False, ev=0.5),
}


def _actors():
    return unreal.get_editor_subsystem(unreal.EditorActorSubsystem).get_all_level_actors()


def _by_label(label):
    return next((a for a in _actors() if a.get_actor_label() == label), None)


def _by_class(name):
    return next((a for a in _actors() if a.get_class().get_name() == name), None)


def _set(obj, prop, val, errs):
    try:
        obj.set_editor_property(prop, val)
    except Exception as e:
        errs.append('%s.%s: %s' % (obj.get_name(), prop, e))


def make_site(row):
    district, variant = SITES[row]
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    ues = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem)
    target = '/Game/Levels/Sites/Lvl_Site_' + row
    errs = []
    if not les.load_level('/Game/Levels/Lvl_BuildTest'):
        return 'could not open Lvl_BuildTest'
    if not unreal.EditorAssetLibrary.does_asset_exist(target):
        w = ues.get_editor_world()
        ok = unreal.EditorLoadingAndSavingUtils.save_map(w, target)   # writes a copy, the editor stays on BuildTest
        del w
    ok = les.load_level(target)
    w = ues.get_editor_world()
    cur = w.get_path_name()
    del w
    if not ok or 'Lvl_Site_' + row not in cur:
        return 'save as failed: %s %s' % (ok, cur)

    # backdrop
    sm = unreal.load_asset('/Game/Sites/Meshes/SM_Site_%s_%d' % (district, variant))
    bd = eas.spawn_actor_from_object(sm, unreal.Vector(0, 0, 0))
    bd.set_actor_label('SiteBackdrop')
    smc = bd.static_mesh_component
    smc.set_collision_profile_name('NoCollision')
    smc.set_mobility(unreal.ComponentMobility.STATIC)

    # plot floor: 40 x 40 m, district-tinted grid
    g = _by_label('BP_Ground')
    s = g.get_actor_scale3d()
    g.set_actor_scale3d(unreal.Vector(s.x * 0.2, s.y * 0.2, s.z))
    for c in g.get_components_by_class(unreal.StaticMeshComponent):
        c.set_material(0, unreal.load_asset('/Game/Sites/Materials/MI_PlotGrid_' + district))

    # invisible walls around the plot (block the player, not the build traces)
    cube = unreal.load_asset('/Engine/BasicShapes/Cube')
    for i, (x, y, sx, sy) in enumerate([(0, -2040, 41, 0.2), (0, 2040, 41, 0.2), (-2040, 0, 0.2, 41), (2040, 0, 0.2, 41)]):
        wall = eas.spawn_actor_from_object(cube, unreal.Vector(x, y, 200))
        wall.set_actor_label('PlotWall_%d' % i)
        wall.set_actor_scale3d(unreal.Vector(sx, sy, 4))
        wall.static_mesh_component.set_collision_profile_name('InvisibleWall')
        wall.set_actor_hidden_in_game(True)
        _set(wall.static_mesh_component, 'cast_shadow', False, errs)
        _set(wall, 'is_editor_only_actor', False, errs)

    # client order for this site (used when the level is opened without ?Demand=)
    cd = _by_label('ClientDemand')
    if cd:
        _set(cd, 'DemandRow', row, errs)

    # lighting
    L = LIGHT[row]
    sun = _by_class('DirectionalLight')
    pitch, yaw, inten, temp = L['sun']
    sun.set_actor_rotation(unreal.Rotator(roll=0, pitch=pitch, yaw=yaw), False)
    lc = sun.get_component_by_class(unreal.DirectionalLightComponent)
    lc.set_intensity(inten)
    _set(lc, 'use_temperature', True, errs)
    _set(lc, 'temperature', float(temp), errs)
    if 'moon' in L:
        mp, my, mi, mt = L['moon']
        moon = eas.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 500), unreal.Rotator(roll=0, pitch=mp, yaw=my))
        moon.set_actor_label('MoonLight')
        mc = moon.get_component_by_class(unreal.DirectionalLightComponent)
        mc.set_intensity(mi)
        _set(mc, 'use_temperature', True, errs)
        _set(mc, 'temperature', float(mt), errs)
        _set(mc, 'atmosphere_sun_light', False, errs)
        _set(mc, 'forward_shading_priority', 0, errs)
    sk = _by_class('SkyLight')
    if sk:
        sk.get_component_by_class(unreal.SkyLightComponent).set_intensity(L['sky'])
    fog = _by_class('ExponentialHeightFog')
    if fog:
        fc = fog.get_component_by_class(unreal.ExponentialHeightFogComponent)
        d, fall, col, vol = L['fog']
        fog.set_actor_location(unreal.Vector(0, 0, 0), False, False)
        _set(fc, 'fog_density', d, errs)
        _set(fc, 'fog_height_falloff', fall, errs)
        _set(fc, 'fog_inscattering_luminance', unreal.LinearColor(col[0], col[1], col[2], 1), errs)
        _set(fc, 'enable_volumetric_fog', vol, errs)
        _set(fc, 'start_distance', 1500.0, errs)
    cl = _by_class('VolumetricCloud')
    if cl and not L['clouds']:
        cl.set_actor_hidden_in_game(True)
        cl.set_is_temporarily_hidden_in_editor(True)
        _set(cl.get_component_by_class(unreal.VolumetricCloudComponent), 'visible', False, errs)
    if L.get('ev') is not None:
        ppv = eas.spawn_actor_from_class(unreal.PostProcessVolume, unreal.Vector(0, 0, 0))
        ppv.set_actor_label('SitePostProcess')
        _set(ppv, 'unbound', True, errs)
        st = ppv.get_editor_property('settings')
        for k, v in [('override_auto_exposure_min_brightness', True), ('auto_exposure_min_brightness', L['ev']),
                     ('override_auto_exposure_max_brightness', True), ('auto_exposure_max_brightness', L['ev']),
                     ('override_bloom_intensity', True), ('bloom_intensity', 1.2)]:
            _set(st, k, v, errs)
        _set(ppv, 'settings', st, errs)

    les.save_current_level()
    return 'ok %s errs=%s' % (cur, errs)


def patch_night(row, ev=2.5, flood=12000.0):
    """Night sites: darker fixed exposure, no motion blur, 4 floodlights on the plot corners."""
    les = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    eas = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    errs = []
    les.load_level('/Game/Levels/Sites/Lvl_Site_' + row)
    ppv = _by_label('SitePostProcess')
    st = ppv.get_editor_property('settings')
    for k, v in [('auto_exposure_min_brightness', ev), ('auto_exposure_max_brightness', ev),
                 ('override_motion_blur_amount', True), ('motion_blur_amount', 0.0)]:
        _set(st, k, v, errs)
    _set(ppv, 'settings', st, errs)
    for a in list(_actors()):
        if a.get_actor_label().startswith('PlotFlood_'):
            eas.destroy_actor(a)
    for i, (x, y) in enumerate([(-1950, -1950), (1950, -1950), (1950, 1950), (-1950, 1950)]):
        yaw = unreal.MathLibrary.radians_to_degrees(unreal.MathLibrary.atan2(-y, -x))
        sl = eas.spawn_actor_from_class(unreal.SpotLight, unreal.Vector(x, y, 1100), unreal.Rotator(roll=0, pitch=-35, yaw=yaw))
        sl.set_actor_label('PlotFlood_%d' % i)
        c = sl.get_component_by_class(unreal.SpotLightComponent)
        c.set_intensity(flood)
        _set(c, 'outer_cone_angle', 55.0, errs)
        _set(c, 'inner_cone_angle', 30.0, errs)
        _set(c, 'attenuation_radius', 6000.0, errs)
        _set(c, 'use_temperature', True, errs)
        _set(c, 'temperature', 4200.0, errs)
    les.save_current_level()
    return 'ok %s errs=%s' % (row, errs)
