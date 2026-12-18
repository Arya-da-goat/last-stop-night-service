extends Node3D

const PLATFORM = [preload("res://art/platform_0.glb"), preload("res://art/platform_1.glb"),
	preload("res://art/platform_2.glb"), preload("res://art/platform_3.glb")]
const SAMPLES = {"step": preload("res://audio/step.wav"), "bell": preload("res://audio/bell.wav"),
	"watch": preload("res://audio/watch.wav"), "punch": preload("res://audio/punch.wav"),
	"end": preload("res://audio/end.wav")}
const INSPECTOR = preload("res://art/inspector.glb")
const ROUTE = [Vector3(-3,0,0),Vector3(2,0,-19),Vector3(-3.9,0,11),Vector3(3,0,-6)]
const NAMES = ["Find Mara’s receiver","Restore the pier route","Find the red master tape","Reach the departure lever"]
const GREEN = Color("#a9ffda")
const AMBER = Color("#ffbd72")
const INK = Color("#102026")
var eye = Camera3D.new()
var ui = Control.new()
var info = Label.new()
var objective = Label.new()
var direction = Label.new()
var panel = ColorRect.new()
var title = Label.new()
var story = Label.new()
var start = Button.new()
var act = Button.new()
var pause_btn = Button.new()
var stick = Label.new()
var target = Label3D.new()
var hunter: Node3D
var lamps = MultiMeshInstance3D.new()
var platform_material = ShaderMaterial.new()
var marker_update = 0.0
var obstacles: Array[Rect2] = []
var state = "menu"
var stage = 0
var elapsed = 0.0
var cycle = 0.0
var step_clock = 0.0
var yaw = 0.0
var pitch = 0.0
var left_id = -1
var right_id = -1
var origin = Vector2.ZERO
var axis = Vector2.ZERO
var noise = 0.0
var cue = -1
var audio = AudioStreamPlayer.new()

var materials = {}
var crest = TextureRect.new()
var console = preload("res://dispatch.gd").new()
var creep = Button.new()
var sneaking = false
var tape = Node3D.new()
var route_lights: Array[MeshInstance3D] = []
var passengers = MultiMeshInstance3D.new()
var final_choice = 0
var final_time = 0.0
var return_point = Vector3.ZERO
const BENCHES = [-13,5,11]
const WORLD_LABELS = ["RADIO DESK","SIGNAL INTERLOCK","LOST PROPERTY"]


func material(color:String, glow:bool=false) -> StandardMaterial3D:
	var key = color + str(glow)
	if not materials.has(key):
		var m = StandardMaterial3D.new()
		m.albedo_color = Color(color)
		if glow:
			m.emission_enabled = true
			m.emission = Color(color)
		materials[key] = m
	return materials[key]

func set_platform_lights(phase:int):
	lamps.material_override = material("ffac65" if phase else "c5f3e5", true)
	var tint = Vector3(1, .78, .62) if phase else Vector3.ONE
	platform_material.set_shader_parameter("inspection_tint", tint)

func build_platform():
	platform_material.shader = preload("res://art/platform.gdshader")
	platform_material.set_shader_parameter("atlas",preload("res://art/station_atlas.jpg"))
	for packed in PLATFORM:
		var node = packed.instantiate()
		add_child(node)
		var meshes = node.find_children("*","MeshInstance3D",true,false)
		if node is MeshInstance3D: meshes.append(node)
		for mesh in meshes: mesh.material_override = platform_material
	var tube = BoxMesh.new()
	tube.size = Vector3(2.45,.065,.20)
	var bank = MultiMesh.new()
	bank.transform_format = MultiMesh.TRANSFORM_3D
	bank.mesh = tube
	bank.instance_count = 8
	for i in bank.instance_count:
		var z = -22 + i*6
		bank.set_instance_transform(i,Transform3D(Basis.IDENTITY,Vector3(-.4,4.015,z)))
		obstacles.append(Rect2(3.5,z-.43,.89,.86))
	lamps.multimesh = bank
	add_child(lamps)
	for z in [-13,5,11]:
		obstacles.append(Rect2(-4.59,z-1.4,1.34,2.8))
	for i in range(3):
		if i<2: sign3(WORLD_LABELS[i],ROUTE[i]+Vector3(0,2.3,0),0,.0045)
		var machine:Vector3=Vector3(-3,0,17) if i==2 else ROUTE[i]
		obstacles.append(Rect2(machine.x-.61,machine.z-.51,1.22,1.02))
	build_story_props()

func prop(parent:Node3D, pos:Vector3, size:Vector3, tint:String) -> MeshInstance3D:
	var n=MeshInstance3D.new()
	var m=BoxMesh.new()
	m.size=size
	n.mesh=m
	n.material_override=material(tint)
	parent.add_child(n)
	n.position=pos
	return n

func build_story_props():
	var crowd=MultiMesh.new()
	crowd.transform_format=MultiMesh.TRANSFORM_3D
	crowd.mesh=preload("res://apparition.gd").passenger()
	crowd.instance_count=12
	for i in 12:
		var pos=Vector3(3.82,0,-6.9) if i==0 else Vector3(1.2+(i%3)*.8,0,-9.5-i*1.15)
		crowd.set_instance_transform(i,Transform3D(Basis().scaled(Vector3.ONE*(1.0+(i%4)*.055)),pos))
	crowd.visible_instance_count=0
	passengers.multimesh=crowd
	add_child(passengers)
	sign3("LOST PROPERTY",Vector3(-3,2.25,17),0,.005)
	var radio=prop(self,ROUTE[0]+Vector3(0,1.84,0),Vector3(.56,.32,.35),"294d50")
	prop(radio,Vector3(.13,.32,-.06),Vector3(.018,.4,.018),"d7cda7")
	prop(radio,Vector3(0,.04,.17),Vector3(.42,.075,.02),"d7cda7")
	for i in 6: prop(radio,Vector3(-.19+i*.046,-.065,.17),Vector3(.018,.07,.02),"17262a")
	for i in 3:
		var n=prop(self,ROUTE[1]+Vector3(-.20+i*.20,1.78,.03),Vector3(.125,.14,.14),"464d4c")
		route_lights.append(n)
	add_child(tape)
	tape.position=ROUTE[2]+Vector3(.19,.56,0)
	prop(tape,Vector3.ZERO,Vector3(.19,.055,.32),"d95c45")
	for z in [-.08,.08]:prop(tape,Vector3(0,.032,z),Vector3(.065,.01,.065),"fff0c7")

func model(scene:PackedScene, at:Vector3, angle:float=0) -> Node3D:
	var node = scene.instantiate()
	add_child(node)
	node.position = at
	node.rotation.y = angle
	return node

func sign3(s:String, at:Vector3, angle:float=0, scale_px:float=0.009) -> Label3D:
	var l = Label3D.new()
	l.text=s
	l.pixel_size=scale_px
	l.font_size=50
	l.outline_size=4
	l.modulate=Color("#ede8d1")
	add_child(l)
	l.position=at
	l.rotation.y=angle
	return l

func _ready():
	var env = Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color=Color("#15232b")
	env.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color=Color("#b8cacf")
	env.ambient_light_energy=0.65
	env.fog_enabled=true
	env.fog_light_color=Color("#203238")
	env.fog_density=0.031
	var world=WorldEnvironment.new()
	world.environment=env
	add_child(world)
	var light=DirectionalLight3D.new()
	light.rotation_degrees=Vector3(-57,-32,0)
	light.light_color=Color("#cbd8c9")
	light.light_energy=.72
	add_child(light)
	build_platform()
	add_child(target)
	target.billboard=BaseMaterial3D.BILLBOARD_ENABLED
	target.pixel_size=.012
	target.font_size=40
	target.modulate=AMBER
	hunter=model(INSPECTOR,Vector3(0,0,-18))
	add_child(eye)
	eye.current=true
	eye.fov=76
	add_child(audio)
	build_ui()
	reset_run()
	overlay("menu","LAST STOP","Dad kept a key to a station that closed in 1986. Tonight its radio calls you by name. It’s Mara, your missing sister. She says the inspector is about to count the passengers again.","ANSWER THE CALL")

func sound(key:String):
	audio.stream=SAMPLES[key]
	audio.play()

func layout(n:Control, parent:Control, anchors:Vector4, offsets:Vector4):
	parent.add_child(n)
	n.anchor_left=anchors.x
	n.anchor_top=anchors.y
	n.anchor_right=anchors.z
	n.anchor_bottom=anchors.w
	n.offset_left=offsets.x
	n.offset_top=offsets.y
	n.offset_right=offsets.z
	n.offset_bottom=offsets.w

func label(n:Label, size:int, color:Color):
	n.add_theme_font_size_override("font_size",size)
	n.add_theme_color_override("font_color",color)
	n.add_theme_constant_override("outline_size",4)
	n.add_theme_color_override("font_outline_color",Color("#11232b"))
	n.mouse_filter=Control.MOUSE_FILTER_IGNORE

func button(n:Button):
	var style=StyleBoxFlat.new()
	style.bg_color=Color("#233b42")
	style.border_color=GREEN
	style.set_border_width_all(1)
	style.set_corner_radius_all(5)
	n.add_theme_stylebox_override("normal",style)
	n.add_theme_font_size_override("font_size",18)
	n.focus_mode=Control.FOCUS_NONE

func build_ui():
	var canvas=CanvasLayer.new()
	add_child(canvas)
	canvas.add_child(ui)
	ui.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	ui.mouse_filter=Control.MOUSE_FILTER_IGNORE
	layout(objective,ui,Vector4.ZERO,Vector4(22,12,620,47))
	label(objective,22,GREEN)
	layout(info,ui,Vector4.ZERO,Vector4(22,48,720,83))
	label(info,17,AMBER)
	layout(direction,ui,Vector4(.5,.5,.5,.5),Vector4(-140,-24,140,24))
	direction.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	label(direction,16,Color.WHITE)
	layout(stick,ui,Vector4(0,1,0,1),Vector4(28,-117,176,-24))
	label(stick,19,Color("#d2eee7"))
	stick.horizontal_alignment=HORIZONTAL_ALIGNMENT_CENTER
	stick.text="◎\nMOVE"
	layout(act,ui,Vector4(1,1,1,1),Vector4(-180,-105,-24,-34))
	button(act)
	act.pressed.connect(interact)
	layout(pause_btn,ui,Vector4(1,0,1,0),Vector4(-96,17,-20,63))
	button(pause_btn)
	pause_btn.text="Pause"
	pause_btn.pressed.connect(pause_game)
	layout(panel,ui,Vector4(0,0,1,1),Vector4.ZERO)
	panel.color=Color.WHITE
	var fade = Gradient.new()
	fade.set_color(0,Color(.018,.043,.05,.97))
	fade.set_color(1,Color(.018,.043,.05,.24))
	var texture = GradientTexture2D.new()
	texture.gradient=fade
	texture.fill_to=Vector2(1,0)
	var backdrop = TextureRect.new()
	backdrop.texture=texture
	backdrop.mouse_filter=Control.MOUSE_FILTER_IGNORE
	layout(backdrop,panel,Vector4(0,0,1,1),Vector4.ZERO)
	panel.color=Color(0,0,0,0)
	var tag=Label.new()
	layout(tag,panel,Vector4(.1,.12,.9,.21),Vector4.ZERO)
	label(tag,17,AMBER)
	tag.text="       DEAD AIR     /     KESTREL QUAY     •     00:13"
	var logo=TextureRect.new()
	logo.texture=preload("res://brand/emblem.png")
	logo.expand_mode=TextureRect.EXPAND_IGNORE_SIZE
	logo.stretch_mode=TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	layout(logo,panel,Vector4(.1,.12,.1,.12),Vector4(-9,-5,21,31))
	crest.texture=preload("res://brand/emblem.png")
	crest.expand_mode=TextureRect.EXPAND_IGNORE_SIZE
	crest.stretch_mode=TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	crest.mouse_filter=Control.MOUSE_FILTER_IGNORE
	layout(crest,panel,Vector4(.70,.23,.94,.69),Vector4.ZERO)
	layout(title,panel,Vector4(.1,.23,.94,.43),Vector4.ZERO)
	label(title,58,Color("#f2eeda"))
	layout(story,panel,Vector4(.1,.43,.68,.74),Vector4.ZERO)
	label(story,20,Color("#c4d8d5"))
	story.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	layout(start,panel,Vector4(.1,.74,.1,.74),Vector4(0,0,280,60))
	button(start)
	start.pressed.connect(begin)
	layout(creep,ui,Vector4(1,1,1,1),Vector4(-315,-105,-189,-34))
	button(creep)
	creep.text="Walk softly"
	creep.pressed.connect(toggle_creep)
	ui.move_child(panel,-1)
	ui.add_child(console)
	console.closed.connect(leave_console)
	console.completed.connect(complete_console)

func reset_run():
	stage=0
	console.frequency=3
	console.circuit=0
	console.voice.stop()
	sneaking=false
	creep.text="Walk softly"
	tape.show()
	passengers.multimesh.visible_instance_count=0
	for n in route_lights:n.material_override=material("464d4c")
	elapsed=0
	cycle=0
	noise=0
	yaw=0
	pitch=0
	cue=-1
	marker_update=0
	set_platform_lights(0)
	eye.position=Vector3(0,1.63,22)
	eye.rotation=Vector3.ZERO
	hunter.position=Vector3(0,0,-17)
	hunter.visible=false
	update_target()

func update_target():
	target.position=ROUTE[stage]+Vector3(0,2.75,0)
	target.text="◇  %02d" % (stage+1)
	objective.text=NAMES[stage]
	act.text=["Tune radio","Work levers","Search bench","Decide"][stage]
	target.visible=stage!=2

func overlay(s:String,heading:String,body:String,action:String):
	state=s
	left_id=-1
	right_id=-1
	axis=Vector2.ZERO
	panel.show()
	for widget in [objective,info,direction,act,pause_btn,stick,creep]: widget.hide()
	crest.visible=s=="menu"
	story.anchor_right=.69 if s=="menu" else .90
	title.text=heading
	story.text=body
	start.text=action
	Input.mouse_mode=Input.MOUSE_MODE_VISIBLE

func begin():
	if state=="lost":
		eye.position=return_point
		cycle=0
		cue=-1
		noise=0
		hunter.hide()
		set_platform_lights(0)
	elif state!="paused":
		reset_run()
	state="playing"
	panel.hide()
	for widget in [objective,info,direction,act,pause_btn,stick,creep]: widget.show()
	if not DisplayServer.is_touchscreen_available():
		Input.mouse_mode=Input.MOUSE_MODE_CAPTURED
	sound("bell")

func pause_game():
	if state=="playing":
		overlay("paused","SERVICE PAUSED",["Find the radio desk. Dad scratched its frequency into the receiver.","Mara said to light Pier and Quay. Leave Tunnel dark.","Find the red tape on the bench beside the Saltwater poster.","Take the tape to platform 02. Decide who gets out."][stage],"RESUME")

func _notification(what):
	if what==NOTIFICATION_APPLICATION_FOCUS_OUT or what==NOTIFICATION_WM_GO_BACK_REQUEST:
		pause_game()

func toggle_creep():
	sneaking=not sneaking
	creep.text="Soft steps ✓" if sneaking else "Walk softly"

func nearest_bench() -> float:
	var closest=INF
	for z in BENCHES:
		closest=minf(closest,Vector2(eye.position.x+3.9,eye.position.z-z).length())
	return closest

func interact():
	if state!="playing":return
	if stage==2 and nearest_bench()<=2.6 and distance_to_target()>2.6:
		overlay("paused","EMPTY BENCH","Just old timetables. Mara said the tape was by the Saltwater poster. Look along the tiled wall.","KEEP LOOKING")
		return
	if distance_to_target()>2.6:return
	state="console"
	axis=Vector2.ZERO
	left_id=-1
	right_id=-1
	Input.mouse_mode=Input.MOUSE_MODE_VISIBLE
	console.open_console(stage)

func leave_console():
	console.hide()
	state="paused"
	begin()

func complete_console(choice:int):
	console.hide()
	if stage==3:
		state="departure"
		final_time=0.0
		final_choice=choice
		hunter.hide()
		eye.position=Vector3(1.1,1.55,-3.0)
		eye.look_at(Vector3(3.4,1.08,-8.5))
		for w in [objective,info,direction,act,pause_btn,stick,creep]:w.hide()
		sound("bell")
		return
	if stage==1:
		for i in 3:route_lights[i].material_override=material("88edbd",true) if i!=1 else material("464d4c")
	if stage==2:
		tape.hide()
		passengers.multimesh.visible_instance_count=1
	return_point=eye.position
	stage+=1
	sound("punch")
	update_target()
	leave_console()

func depart(dt:float):
	final_time+=dt
	if final_choice==1:
		var count=clampi(1+int(final_time*3),1,12)
		if passengers.multimesh.visible_instance_count!=count:
			passengers.multimesh.visible_instance_count=count
			if count%3==0:sound("punch")
		eye.look_at(Vector3(3.4,1.08,-8.5-final_time*1.8))
	else:
		eye.position.z-=dt*.63
	if final_time<4.2:return
	var choice=final_choice
	sound("end")
	if choice==0:
		overlay("won","TWO SEATS HOME","Mara steps onto the train with you. At dawn, Dad sets three cups on the table. From the kitchen radio, eleven strangers are still asking for the time.","PLAY AGAIN")
	else:
		overlay("won","END OF THE LINE","Twelve names crackle over the speakers. The inspector takes off his cap. His is the last name on the tape. At sunrise you and Mara walk home along a silent track.","PLAY AGAIN")

func distance_to_target() -> float:
	return Vector2(eye.position.x-ROUTE[stage].x,eye.position.z-ROUTE[stage].z).length()

func look_by(v:Vector2):
	yaw-=v.x*.004
	pitch=clampf(pitch-v.y*.003,-1.12,1.12)

func _input(e):
	if e is InputEventScreenTouch and not e.pressed:
		if e.index==left_id:
			left_id=-1
			axis=Vector2.ZERO
		if e.index==right_id:
			right_id=-1
	if state!="playing":
		return
	if e is InputEventKey and e.pressed and not e.echo:
		if e.keycode==KEY_C: toggle_creep()
		if e.keycode==KEY_E: interact()
		if e.keycode==KEY_ESCAPE: pause_game()
	if e is InputEventMouseMotion and Input.mouse_mode==Input.MOUSE_MODE_CAPTURED:
		look_by(e.relative)
	if e is InputEventScreenTouch and e.pressed:
		if creep.get_global_rect().has_point(e.position) or act.get_global_rect().has_point(e.position) or pause_btn.get_global_rect().has_point(e.position): return
		if e.position.x<ui.size.x*.48 and left_id==-1:
			left_id=e.index
			origin=e.position
		elif right_id==-1:
			right_id=e.index
	if e is InputEventScreenDrag:
		if e.index==left_id: axis=((e.position-origin)/55).limit_length()
		if e.index==right_id: look_by(e.relative)

func clear_at(x:float,z:float) -> bool:
	if x < -4.68 or x > 4.6 or absf(z)>25.3: return false
	for rect in obstacles:
		if rect.has_point(Vector2(x,z)): return false
	return true

func _physics_process(dt):
	if state=="departure":
		depart(dt)
		return
	if state!="playing": return
	elapsed+=dt
	var move=axis+Vector2(float(Input.is_key_pressed(KEY_D))-float(Input.is_key_pressed(KEY_A)),float(Input.is_key_pressed(KEY_S))-float(Input.is_key_pressed(KEY_W)))
	yaw+=(float(Input.is_key_pressed(KEY_LEFT))-float(Input.is_key_pressed(KEY_RIGHT)))*dt*2.2
	eye.rotation=Vector3(pitch,yaw,0)
	move=move.limit_length()
	var shift=Vector3(move.x,0,move.y).rotated(Vector3.UP,yaw)*(1.25 if sneaking else 3.55)*dt
	var before=eye.position
	if clear_at(before.x+shift.x,before.z): eye.position.x+=shift.x
	if clear_at(eye.position.x,before.z+shift.z): eye.position.z+=shift.z
	var walking=before.distance_to(eye.position)>.003
	if walking:
		step_clock+=dt
		if step_clock>.49:
			step_clock=0
			if not audio.playing: sound("step")
	eye.position.y=1.63+.023*sin(step_clock*TAU/.49) if walking else 1.63
	marker_update -= dt
	if marker_update <= 0:
		marker_update = .08
		var distance = distance_to_target()
		var to_goal:Vector3=ROUTE[stage]-eye.position
		var angle=wrapf(atan2(-to_goal.x,-to_goal.z)-yaw,-PI,PI)
		var arrow="◇" if absf(angle)<.32 else ("◀" if angle>0 else "▶")
		direction.text="%s   %d m" % [arrow,ceili(distance)]
		act.disabled=(nearest_bench() if stage==2 else distance)>2.6
		if stage==2: direction.text=""
	if stage==0:
		info.text="Left thumb moves   •   Drag right to look   •   Follow the radio marker"
		return
	cycle=fmod(cycle+dt,13.0)
	var phase=0 if cycle<7.5 else (1 if cycle<9.7 else 2)
	if phase!=cue:
		cue=phase
		if phase>0: sound("watch" if phase==2 else "bell")
		set_platform_lights(phase)
		if phase==1:
			var forward=Vector3(-sin(yaw),0,-cos(yaw))
			hunter.position=eye.position+forward*6
			hunter.position.x=clampf(hunter.position.x,-4.4,4.4)
			hunter.position.z=clampf(hunter.position.z,-24,24)
			hunter.position.y=0
		hunter.visible=phase>0
	if phase==2 and walking and not sneaking:
		noise+=dt
		hunter.position=hunter.position.move_toward(Vector3(eye.position.x,0,eye.position.z),dt*4)
	else: noise=maxf(0,noise-dt*1.25)
	if hunter.visible:
		var face=Vector3(eye.position.x,0,eye.position.z)
		if face.distance_to(hunter.position)>.04: hunter.look_at(face,Vector3.UP,true)
	info.text=[("Search the benches beside the Saltwater poster" if stage==2 else "Line clear   •   Proceed"),"Bell   •   Switch to soft steps or stop","Inspection   •   Soft steps are safe"][phase]
	if noise>.25: info.text="HE HEARD YOU   •   Stop moving"
	if noise>1.2:
		sound("end")
		overlay("lost","COUNTED","The inspector pencils your name into his ledger. Mara rewinds the receiver. Try the crossing again. Stop or use soft steps when the bell rings.","RETRY CROSSING")
