extends SceneTree

func _initialize():
	call_deferred("run")

func run():
	var g=load("res://Station.tscn").instantiate()
	root.add_child(g)
	await process_frame
	g.begin()
	g.interact()
	assert(g.stage==0)
	var e=InputEventScreenTouch.new()
	e.index=0
	e.position=Vector2(75,340)
	e.pressed=true
	g._input(e)
	var drag=InputEventScreenDrag.new()
	drag.index=0
	drag.position=Vector2(75,280)
	g._input(drag)
	var before=g.eye.position
	g._physics_process(.1)
	assert(g.eye.position.z<before.z)
	e.pressed=false
	g._input(e)
	assert(g.axis==Vector2.ZERO)
	for i in 4:
		g.eye.position=g.ROUTE[i]+Vector3(0,1.63,1.2)
		g.interact()
	assert(g.state=="won")
	g.begin()
	g.eye.position=g.ROUTE[0]+Vector3(0,1.63,1.2)
	g.interact()
	g.eye.position=Vector3(0,1.63,8)
	g.cycle=9.68
	for i in 80: g._physics_process(.016)
	assert(g.state=="playing" and g.noise==0)
	g.axis=Vector2(0,-1)
	for i in 85: g._physics_process(.016)
	assert(g.state=="lost")
	g.begin()
	g.pause_game()
	assert(g.state=="paused")
	g.begin()
	assert(g.state=="playing" and g.stage==0)
	print("PASS: touch movement, interaction range, four objectives, both endings, freeze, restart, pause.")
	g.audio.stop()
	g.queue_free()
	await process_frame
	await process_frame
	quit()
