extends Node3D
## INS reusable procedural 3D motion proof.
## All geometry and animation originate in this project; no paid media API/assets.

const FPS: float = 15.0
var scene_id: String = ""
var scene_params: Dictionary = {}
var frame_number: int = 0
var camera: Camera3D
var light: DirectionalLight3D

var human: Node3D
var cat: Node3D
var cars: Array[Node3D] = []
var trees: Array[Node3D] = []
var debris: Array[Node3D] = []
var rainfall: Array[Node3D] = []

func _ready() -> void:
    scene_id = OS.get_environment("INS_SCENE")
    if scene_id.is_empty():
        scene_id = "scale_shift"
    var raw: Variant = JSON.parse_string(FileAccess.get_file_as_string("res://scene_catalog.json"))
    if not (raw is Dictionary):
        push_error("Invalid scene catalog")
        get_tree().quit(4)
        return
    var found := false
    for entry in raw.get("scenes", []):
        if entry.get("id") == scene_id:
            scene_params = entry.get("params", {})
            found = true
            break
    if not found:
        push_error("Unsupported scene: " + scene_id)
        get_tree().quit(3)
        return
    _stage()
    match scene_id:
        "scale_shift":
            _scale_story()
        "future_traffic":
            _future_city()
        "forest_storm":
            _forest_storm()
        _:
            push_error("Missing scene implementation: " + scene_id)
            get_tree().quit(5)
    print("INS_SCENE_READY: ", scene_id)

func _material(color: Color, metallic: float = 0.0) -> StandardMaterial3D:
    var m := StandardMaterial3D.new()
    m.albedo_color = color
    m.roughness = 0.67
    m.metallic = metallic
    return m

func _mesh(parent: Node3D, mesh: Mesh, pos: Vector3, color: Color) -> MeshInstance3D:
    var obj := MeshInstance3D.new()
    obj.mesh = mesh
    obj.material_override = _material(color)
    obj.position = pos
    parent.add_child(obj)
    return obj

func _box(parent: Node3D, pos: Vector3, size: Vector3, color: Color) -> MeshInstance3D:
    var m := BoxMesh.new()
    m.size = size
    return _mesh(parent, m, pos, color)

func _ball(parent: Node3D, pos: Vector3, radius: float, color: Color) -> MeshInstance3D:
    var m := SphereMesh.new()
    m.radius = radius
    m.height = radius * 2.0
    m.radial_segments = 12
    m.rings = 6
    return _mesh(parent, m, pos, color)

func _column(parent: Node3D, pos: Vector3, height: float, radius: float, color: Color, tip: float = -1.0) -> MeshInstance3D:
    var m := CylinderMesh.new()
    m.bottom_radius = radius
    m.top_radius = radius if tip < 0.0 else tip
    m.height = height
    m.radial_segments = 9
    return _mesh(parent, m, pos, color)

func _group(pos: Vector3 = Vector3.ZERO) -> Node3D:
    var g := Node3D.new()
    add_child(g)
    g.position = pos
    return g

func _stage() -> void:
    camera = Camera3D.new()
    camera.fov = 48.0
    camera.position = Vector3(10, 7, 16)
    add_child(camera)
    camera.make_current()
    light = DirectionalLight3D.new()
    light.light_energy = 1.7
    light.rotation_degrees = Vector3(-50, -40, 0)
    add_child(light)
    var world := WorldEnvironment.new()
    var environment := Environment.new()
    environment.background_mode = Environment.BG_COLOR
    environment.background_color = Color(0.10, 0.15, 0.22)
    environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
    environment.ambient_light_color = Color(0.69, 0.73, 0.80)
    environment.ambient_light_energy = 0.8
    world.environment = environment
    add_child(world)

func _look(target: Vector3) -> void:
    camera.look_at(target, Vector3.UP)

func _make_human(parent: Node3D) -> Node3D:
    var h := Node3D.new()
    parent.add_child(h)
    _ball(h, Vector3(0, 1.7, 0), 0.27, Color(0.94, 0.68, 0.45))
    _box(h, Vector3(0, 1.10, 0), Vector3(0.47, 0.84, 0.28), Color(0.22, 0.67, 0.95))
    for side in [-1.0, 1.0]:
        _column(h, Vector3(side * 0.17, 0.40, 0), 0.72, 0.09, Color(0.20, 0.24, 0.44))
        _column(h, Vector3(side * 0.34, 1.16, 0), 0.75, 0.075, Color(0.94, 0.68, 0.45))
    return h

func _make_cat(parent: Node3D) -> Node3D:
    var c := Node3D.new()
    parent.add_child(c)
    var fur := Color(0.92, 0.47, 0.12)
    _ball(c, Vector3(0, 1.06, 0), 0.95, fur)
    _ball(c, Vector3(0, 2.13, 0.27), 0.73, fur)
    for side in [-1.0, 1.0]:
        _column(c, Vector3(side * 0.46, 2.73, 0.27), 0.60, 0.30, fur, 0.0)
        _ball(c, Vector3(side * 0.30, 2.23, 0.87), 0.10, Color(0.14, 0.24, 0.17))
        _column(c, Vector3(side * 0.58, 0.37, 0.52), 0.70, 0.22, fur)
    _ball(c, Vector3(0, 1.96, 0.94), 0.12, Color(0.95, 0.42, 0.48))
    for j in range(4):
        _ball(c, Vector3(-0.78 - 0.14 * j, 0.80 + 0.32 * j, -0.65), 0.19, fur)
    return c

func _scale_story() -> void:
    camera.position = Vector3(0, 5.2, 14.5)
    _look(Vector3(0, 1.3, 0))
    _box(self, Vector3(0, -0.15, 0), Vector3(20, 0.30, 15), Color(0.67, 0.54, 0.39))
    _box(self, Vector3(0, 4, -6), Vector3(20, 8, 0.25), Color(0.38, 0.52, 0.63))
    _box(self, Vector3(-6.2, 0.8, -3), Vector3(2.4, 1.6, 1.5), Color(0.34, 0.30, 0.38))
    _box(self, Vector3(0, 3.5, -5.85), Vector3(3.1, 2.8, 0.1), Color(0.64, 0.81, 0.94))
    human = _make_human(self)
    human.position = Vector3(-1.8, 0, 1)
    cat = _make_cat(self)
    cat.position = Vector3(4.0, 0, -0.8)

func _make_vehicle(pos: Vector3, color: Color) -> Node3D:
    var v := _group(pos)
    _box(v, Vector3.ZERO, Vector3(1.65, 0.42, 2.8), color)
    _box(v, Vector3(0, 0.36, -0.12), Vector3(1.19, 0.39, 1.30), Color(0.23, 0.72, 0.93))
    for side in [-1.0, 1.0]:
        _ball(v, Vector3(side * 0.62, -0.30, 0.92), 0.20, Color(0.25, 0.91, 1.0))
        _ball(v, Vector3(side * 0.62, -0.28, -1.28), 0.15, Color(1.0, 0.34, 0.20))
    return v

func _future_city() -> void:
    camera.position = Vector3(12, 9, 17)
    _look(Vector3(0, 3.6, -2.5))
    _box(self, Vector3(0, -0.25, 0), Vector3(29, 0.5, 50), Color(0.055, 0.065, 0.10))
    _box(self, Vector3(0, 0.04, 0), Vector3(4.0, 0.05, 50), Color(0.19, 0.21, 0.30))
    var rng := RandomNumberGenerator.new()
    rng.seed = 6714
    for side in [-1.0, 1.0]:
        for i in range(9):
            var h := rng.randf_range(4.5, 13.0)
            var x: float = float(side) * rng.randf_range(5.0, 8.1)
            var z := float(i) * 5.0 - 21.0
            var shade := Color(0.12, rng.randf_range(0.19, 0.31), rng.randf_range(0.34, 0.47))
            _box(self, Vector3(x, h/2.0, z), Vector3(3.2, h, 3.1), shade)
            for k in range(int(h)):
                var window_color := Color(0.20, 0.81, 0.95) if (i+k) % 3 != 0 else Color(0.95, 0.41, 0.75)
                _box(self, Vector3(x - side * 1.64, float(k)+0.65, z), Vector3(0.05, 0.34, 0.90), window_color)
    var colors := [Color(0.94, 0.29, 0.49), Color(0.27, 0.90, 0.89), Color(0.89, 0.83, 0.30), Color(0.64, 0.42, 0.93)]
    for j in range(int(scene_params.get("traffic_density", 4))):
        cars.append(_make_vehicle(Vector3(-1.3 + 0.85 * j, 2.1 + 0.55 * j, -19 + j * 7), colors[j % colors.size()]))

func _make_tree(pos: Vector3, height: float) -> Node3D:
    var tree := _group(pos)
    _column(tree, Vector3(0, height * 0.5, 0), height, 0.15, Color(0.25, 0.14, 0.09))
    _ball(tree, Vector3(0, height + 0.48, 0), 0.70, Color(0.08, 0.34, 0.21))
    _ball(tree, Vector3(0.35, height + 0.04, 0), 0.59, Color(0.10, 0.39, 0.23))
    _ball(tree, Vector3(-0.32, height + 0.20, 0), 0.61, Color(0.07, 0.26, 0.16))
    return tree

func _forest_storm() -> void:
    camera.position = Vector3(0, 5, 16)
    _look(Vector3(0, 2.2, 0))
    light.light_energy = 0.8
    _box(self, Vector3(0, -0.15, 0), Vector3(22, 0.3, 18), Color(0.11, 0.22, 0.13))
    for i in range(10):
        var x := -9.0 + 2.0 * i
        var z := -2.0 + float(i % 3) * 1.1
        trees.append(_make_tree(Vector3(x, 0, z), 2.5 + 0.3 * (i % 4)))
    var rng := RandomNumberGenerator.new()
    rng.seed = 1357
    for i in range(45):
        var g := _group(Vector3(rng.randf_range(-10, 9), rng.randf_range(0.4, 3.7), rng.randf_range(-1, 3)))
        _box(g, Vector3.ZERO, Vector3(0.23, 0.06, 0.10), Color(0.46, 0.34, 0.14))
        debris.append(g)
    for i in range(int(scene_params.get("rain_count", 38))):
        var g := _group(Vector3(rng.randf_range(-11, 11), rng.randf_range(1, 7), rng.randf_range(-5, 7)))
        var stroke := _column(g, Vector3.ZERO, 0.45, 0.012, Color(0.59, 0.75, 0.89))
        stroke.rotation.z = -0.45
        rainfall.append(g)

func _process(_delta: float) -> void:
    var t := float(frame_number) / FPS
    frame_number += 1
    match scene_id:
        "scale_shift":
            var s := lerpf(1.0, float(scene_params.get("human_final_scale", 0.25)), smoothstep(0.45, 2.35, t))
            human.scale = Vector3.ONE * s
            cat.position.x = 4.0 - float(scene_params.get("cat_approach", 2.2)) * smoothstep(0.6, 2.9, t)
            cat.rotation.y = 0.08 * sin(t * 2.4)
        "future_traffic":
            var speed := float(scene_params.get("vehicle_speed", 8.0))
            for i in range(cars.size()):
                cars[i].position.z = -19.0 + float(i) * 7.0 + t * speed
                cars[i].position.y = 2.1 + 0.55 * float(i) + 0.10 * sin(t * 4.0 + i)
                cars[i].rotation.y = 0.09 * sin(t * 2.0 + i)
        "forest_storm":
            var gust := smoothstep(0.3, 1.7, t)
            var power := float(scene_params.get("wind_strength", 0.65))
            for i in range(trees.size()):
                trees[i].rotation.z = -power * gust * (0.8 + 0.18 * sin(t * 7.0 + i))
            for i in range(debris.size()):
                var p := debris[i].position
                p.x = -10.0 + fposmod(float(i) * 1.81 + t * (4.5 + 0.16 * float(i % 5)) * gust, 20.0)
                p.y = 0.7 + 0.20 * float(i % 12) + 0.30 * sin(t * 4.5 + i)
                debris[i].position = p
                debris[i].rotation.z = t * (1.2 + 0.2 * float(i % 5))
            for i in range(rainfall.size()):
                var p := rainfall[i].position
                p.x = -11.0 + fposmod(float(i) * 3.14 + 2.5 * t, 22.0)
                p.y = 0.3 + fposmod(float(i) * 1.79 - 10.0 * t, 7.0)
                rainfall[i].position = p
