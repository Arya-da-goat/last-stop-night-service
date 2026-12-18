extends SceneTree

func _initialize():call_deferred("run")

func at_console(g,idx:int):
	g.eye.position=g.ROUTE[idx]+Vector3(0,1.63,1.15)
	g.interact()
	assert(g.state=="console")

func mission(g,ending:int):
	at_console(g,0)
	g.console.choose(1)
	assert(not g.console.locked)
	g.console.dial.value=17
	g.console.choose(1)
	assert(g.console.locked)
	g.console.choose(3)
	assert(g.stage==1)
	at_console(g,1)
	g.console.choose(3)
	assert(g.stage==1)
	g.console.choose(0)
	g.console.choose(2)
	g.console.choose(3)
	assert(g.stage==2)
	g.eye.position=Vector3(-3.3,1.63,-13)
	g.interact()
	assert(g.state=="paused")
	g.begin()
	at_console(g,2)
	g.console.choose(0)
	assert(g.stage==3 and not g.tape.visible)
	at_console(g,3)
	g.console.choose(ending)
	assert(g.state=="departure")
	for i in 280:g._physics_process(.016)
	assert(g.state=="won")
	assert(g.passengers.multimesh.visible_instance_count==(12 if ending else 1))

func run():
	var g=load("res://Station.tscn").instantiate()
	root.add_child(g)
	await process_frame
	g.begin()
	g.interact()
	assert(g.state=="playing")
	var press=InputEventScreenTouch.new()
	press.index=0
	press.position=Vector2(75,340)
	press.pressed=true
	g._input(press)
	var drag=InputEventScreenDrag.new()
	drag.index=0
	drag.position=Vector2(75,280)
	g._input(drag)
	var before=g.eye.position
	g._physics_process(.1)
	assert(g.eye.position.z<before.z)
	press.pressed=false
	g._input(press)
	assert(g.axis==Vector2.ZERO)
	for ending in 2:
		mission(g,ending)
		g.begin()
	at_console(g,0)
	g.console.dial.value=17
	g.console.choose(1)
	g.console.choose(3)
	g.eye.position=Vector3(0,1.63,8)
	g.cycle=9.68
	g.axis=Vector2(0,-1)
	g.toggle_creep()
	for i in 80:g._physics_process(.016)
	assert(g.state=="playing" and g.noise==0)
	g.toggle_creep()
	for i in 82:g._physics_process(.016)
	assert(g.state=="lost")
	g.begin()
	assert(g.stage==1 and g.state=="playing")
	g.pause_game()
	assert(g.state=="paused")
	print("PASS: radio tuning, circuit, clue search, two departures, soft steps, checkpoint retry, touch and pause.")
	g.audio.stop()
	g.console.voice.stop()
	g.queue_free()
	await create_timer(.25).timeout
	quit()
