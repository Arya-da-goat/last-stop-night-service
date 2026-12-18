extends SceneTree

# Compare identical, warmed camera shots at 960x540 on the same renderer.
func _initialize():
	call_deferred("run")

func run():
	var game = load("res://Station.tscn").instantiate()
	root.add_child(game)
	await process_frame
	var captures=OS.get_environment("STATION_CAPTURES")
	if not captures.is_empty() and game.get("console")!=null:
		for i in 8: await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png(captures+"/title.png")
	game.begin()
	game.set_physics_process(false)
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	Engine.max_fps = 0
	var views = [
		["platform",Vector3(0,1.63,22),Vector3(.5,1.55,-3)],
		["train",Vector3(-2,1.63,2),Vector3(6.5,1.55,-6)],
		["hall",Vector3(1,1.63,-18),Vector3(-3.6,1.5,-8)]]
	for view in views:
		game.eye.position=view[1]
		game.eye.look_at(view[2])
		for i in 30: await RenderingServer.frame_post_draw
		var times = PackedFloat64Array()
		var calls = PackedInt32Array()
		var start = Time.get_ticks_usec()
		for i in 100:
			await RenderingServer.frame_post_draw
			var now = Time.get_ticks_usec()
			times.append(float(now-start)/1000.0)
			calls.append(RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME))
			start = now
		times.sort()
		calls.sort()
		print("BENCH ",view[0]," calls=",calls[50]," median_ms=",snappedf(times[50],.01)," p95_ms=",snappedf(times[94],.01))
		if calls[50] < 1:
			quit(1)
			return
		var dir = OS.get_environment("STATION_CAPTURES")
		if not dir.is_empty():
			root.get_texture().get_image().save_png(dir+"/"+view[0]+".png")
	game.queue_free()
	await process_frame
	quit()
