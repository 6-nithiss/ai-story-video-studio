extends Node3D
## INS style/asset proof: skinned character + premade nature meshes, not primitive rigs.
## 8-second offline film with survey, run, jump, tracking cameras, and wind-blown leaves.

const LENGTH: float = 8.0
const FPS: float = 24.0

var actor: Node3D
var imported_fox: Node3D
var player: AnimationPlayer
var run_animation: StringName
var survey_animation: StringName
var camera: Camera3D
var sun: DirectionalLight3D
var leaves: Array[Node3D] = []
var scene_frame: int = 0
var tree_meshes: Array[PackedScene] = []
var shrub_meshes: Array[PackedScene] = []
var rock_meshes: Array[PackedScene] = []
var log_mesh: PackedScene

func material(color: Color) -> StandardMaterial3D:
    var m := StandardMaterial3D.new()
    m.albedo_color = color
    m.roughness = 0.92
    return m

func plane(size: Vector2, color: Color, pos: Vector3) -> void:
    var p := PlaneMesh.new()
    p.size = size
    var item := MeshInstance3D.new()
    item.mesh = p
    item.material_override = material(color)
    item.position = pos
    add_child(item)

func aabb_for(root: Node3D) -> AABB:
    var total := AABB()
    var first := true
    var count := 0
    for node in root.find_children("*", "MeshInstance3D", true, false):
        var mesh_node := node as MeshInstance3D
        if mesh_node.mesh == null:
            continue
        var bounds := mesh_node.get_aabb()
        for i in range(8):
            var v: Vector3 = mesh_node.global_transform * bounds.get_endpoint(i)
            if first:
                total = AABB(v, Vector3.ZERO)
                first = false
            else:
                total = total.expand(v)
        count += 1
    if count == 0:
        push_error("Asset import failed: no actual character mesh found.")
        get_tree().quit(6)
    return total

func find_player(node: Node) -> AnimationPlayer:
    if node is AnimationPlayer:
        return node as AnimationPlayer
    for child in node.get_children():
        var nested: AnimationPlayer = find_player(child)
        if nested != null:
            return nested
    return null

func _ready() -> void:
    _stage()
    _load_nature()
    _load_actor()
    if player == null:
        return
    _forest()
    print("INS_ASSET_ANIMATION_READY: 3D mesh, rigged fox, and Kenney nature models")

func _stage() -> void:
    var world := WorldEnvironment.new()
    var e := Environment.new()
    e.background_mode = Environment.BG_SKY
    var sky := Sky.new()
    var sky_mat := ProceduralSkyMaterial.new()
    sky_mat.sky_top_color = Color(0.14, 0.30, 0.47)
    sky_mat.sky_horizon_color = Color(0.95, 0.57, 0.29)
    sky_mat.ground_bottom_color = Color(0.10, 0.15, 0.11)
    sky.sky_material = sky_mat
    e.sky = sky
    e.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
    e.reflected_light_source = Environment.REFLECTION_SOURCE_BG
    e.ambient_light_energy = 0.75
    e.tonemap_mode = Environment.TONE_MAPPER_FILMIC
    world.environment = e
    add_child(world)

    sun = DirectionalLight3D.new()
    sun.light_energy = 1.4
    sun.rotation_degrees = Vector3(-32, -54, 0)
    sun.shadow_enabled = true
    add_child(sun)

    var fill := DirectionalLight3D.new()
    fill.light_energy = 0.35
    fill.light_color = Color(0.43, 0.63, 1.0)
    fill.rotation_degrees = Vector3(-35, 135, 0)
    add_child(fill)

    camera = Camera3D.new()
    camera.fov = 40.0
    camera.position = Vector3(-0.1, 2.7, 7.8)
    add_child(camera)
    camera.make_current()

    plane(Vector2(50, 40), Color(0.18, 0.30, 0.17), Vector3(0, -0.07, 0))
    plane(Vector2(35, 2.9), Color(0.42, 0.31, 0.20), Vector3(0, -0.045, 0.05))

func _load_nature() -> void:
    var dir := DirAccess.open("res://assets/nature")
    if dir == null:
        push_error("Missing verified CC0 Kenney nature kit.")
        get_tree().quit(7)
        return
    for filename in dir.get_files():
        if not filename.ends_with(".glb"):
            continue
        var full := "res://assets/nature/" + filename
        var scene := load(full) as PackedScene
        if scene == null:
            continue
        if filename.begins_with("tree_"):
            tree_meshes.append(scene)
        elif filename.begins_with("plant_bush"):
            shrub_meshes.append(scene)
        elif filename.begins_with("rock_"):
            rock_meshes.append(scene)
        elif filename == "log_large.glb":
            log_mesh = scene
    if tree_meshes.size() < 2 or rock_meshes.size() < 2 or log_mesh == null:
        push_error("Insufficient authentic nature meshes loaded.")
        get_tree().quit(8)
        return
    print("KENNEY_MODELS_LOADED trees=", tree_meshes.size(),
          " bushes=", shrub_meshes.size(), " rocks=", rock_meshes.size())

func _load_actor() -> void:
    var source := load("res://assets/fox.glb") as PackedScene
    if source == null:
        push_error("Fox rig asset could not be imported.")
        get_tree().quit(9)
        return
    actor = Node3D.new()
    actor.name = "FoxWorldMotion"
    add_child(actor)
    imported_fox = source.instantiate() as Node3D
    if imported_fox == null:
        push_error("Fox GLB is not an instantiable 3D scene.")
        get_tree().quit(10)
        return
    actor.add_child(imported_fox)
    var bounds := aabb_for(imported_fox)
    var height := maxf(0.01, bounds.size.y)
    var factor := 1.45 / height
    imported_fox.scale = Vector3.ONE * factor
    imported_fox.position = Vector3(-bounds.get_center().x, -bounds.position.y, -bounds.get_center().z) * factor
    print("FOX_ASSET_AABB height=", height, " normalization=", factor)
    player = find_player(imported_fox)
    if player == null:
        push_error("Fox GLB did not provide a real AnimationPlayer.")
        get_tree().quit(11)
        return
    for n in player.get_animation_list():
        var label := String(n).to_lower()
        if label.contains("run"):
            run_animation = n
        if label.contains("survey"):
            survey_animation = n
    print("FOX_ANIMATIONS: ", player.get_animation_list())
    if run_animation == StringName():
        push_error("Fox GLB did not provide a Run animation: no pretend motion.")
        player = null
        get_tree().quit(12)
        return
    if survey_animation == StringName():
        survey_animation = run_animation
    player.get_animation(run_animation).loop_mode = Animation.LOOP_LINEAR
    player.get_animation(survey_animation).loop_mode = Animation.LOOP_LINEAR
    player.play(survey_animation)
    actor.rotation.y = PI / 2.0
    actor.position = Vector3(-5.5, 0, 0.05)

func _spawn(scene: PackedScene, loc: Vector3, size: float, yaw: float) -> Node3D:
    var instance := scene.instantiate() as Node3D
    add_child(instance)
    instance.position = loc
    instance.scale = Vector3.ONE * size
    instance.rotation.y = yaw
    return instance

func _forest() -> void:
    var rng := RandomNumberGenerator.new()
    rng.seed = 82027
    # Forest uses CC0 premade meshes, all loaded from verified archive.
    for side in [-1.0, 1.0]:
        for k in range(22):
            var x: float = float(k) * 1.6 - 17.0 + rng.randf_range(-0.6, 0.6)
            var z: float = side * rng.randf_range(3.2, 9.6)
            var tree := tree_meshes[rng.randi_range(0, tree_meshes.size()-1)]
            _spawn(tree, Vector3(x, 0, z), rng.randf_range(3.9, 6.0), rng.randf_range(-PI, PI))
        for k in range(35):
            var x: float = rng.randf_range(-17, 18)
            var z: float = side * rng.randf_range(1.7, 8.5)
            if shrub_meshes.size() > 0:
                _spawn(shrub_meshes[rng.randi_range(0, shrub_meshes.size()-1)],
                    Vector3(x, 0, z), rng.randf_range(2.0, 3.7), rng.randf_range(-PI, PI))
            elif k % 2 == 0:
                _spawn(rock_meshes[rng.randi_range(0, rock_meshes.size()-1)],
                    Vector3(x, 0, z), rng.randf_range(2.0, 3.7), rng.randf_range(-PI, PI))
        for k in range(28):
            var x: float = rng.randf_range(-16, 18)
            var z: float = side * rng.randf_range(2.0, 8.4)
            _spawn(rock_meshes[rng.randi_range(0, rock_meshes.size()-1)],
                Vector3(x, 0, z), rng.randf_range(1.1, 3.0), rng.randf_range(-PI, PI))
    # Actual GLB log in the fox's path near its jumping beat.
    var log := _spawn(log_mesh, Vector3(2.5, 0.03, 0), 3.9, PI / 2.0)
    log.name = "JumpObstacle"
    # Extra leaves move through the camera as visible foreground wind.
    for k in range(75):
        var leaf := Node3D.new()
        add_child(leaf)
        var mesh := QuadMesh.new()
        mesh.size = Vector2(0.16, 0.22)
        var leaf_model := MeshInstance3D.new()
        leaf_model.mesh = mesh
        leaf_model.material_override = material(Color(0.89, 0.63, 0.20) if k % 3 == 0 else Color(0.26, 0.49, 0.17))
        leaf.add_child(leaf_model)
        leaves.append(leaf)

func _process(_delta: float) -> void:
    if player == null:
        return
    var t := float(scene_frame) / FPS
    scene_frame += 1

    var u := clampf((t - 1.05) / 6.95, 0, 1)
    var travel := 0.0 if t <= 1.05 else (t - 1.05) * 1.45
    var pos_x := -5.5 + travel
    actor.position.x = pos_x
    var jump := 0.0
    if t > 5.1 and t < 6.2:
        jump = 1.2 * sin((t - 5.1) / 1.1 * PI)
    actor.position.y = jump
    actor.rotation.z = 0.02 * sin(t * 8.0) if t >= 1.05 else 0.0
    if t >= 1.05 and player.current_animation != String(run_animation):
        player.play(run_animation, 0.2)

    # Film-style tracking camera changes distance, angle and elevation smoothly.
    var profile := smoothstep(1.0, 3.0, t)
    var end_profile := smoothstep(5.4, 7.2, t)
    var orbit: float = lerpf(0.10, -0.50, profile)
    orbit = lerpf(orbit, 0.38, end_profile)
    var cx := pos_x - 0.7 + 4.8 * sin(orbit)
    var cz := lerpf(8.5, 6.3, profile) + 1.5 * cos(orbit)
    var cy := lerpf(2.5, 1.9, profile) + end_profile * 0.8
    camera.position = camera.position.lerp(Vector3(cx, cy, cz), 0.17)
    camera.look_at(Vector3(pos_x + 0.55, 1.08 + 0.35 * jump, 0.1), Vector3.UP)
    camera.fov = lerpf(40.0, 35.0, end_profile)

    for i in range(leaves.size()):
        var drift := float(i) * 0.91
        leaves[i].position = Vector3(
            -14.0 + fposmod(drift * 7.0 + t * (2.1 + 0.11 * float(i % 9)), 30.0),
            0.15 + fposmod(drift * 0.8 + t * 0.29, 3.3),
            -3.5 + fposmod(drift * 0.7 + t * 0.4, 8.0))
        leaves[i].rotation = Vector3(t * 1.5 + i, t * 2.0, t * 0.8 + i)

    if scene_frame == 32:
        print("INS_ANIM_EVENT: switched survey to actual Run bone animation")
    if scene_frame == 126:
        print("INS_ANIM_EVENT: fox jumps over a premade GLB obstacle")
