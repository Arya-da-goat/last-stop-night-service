extends Control

signal closed
signal completed(choice: int)

const PAPER = Color("#fff0c7")
const AMBER = Color("#ffb85b")
const MINT = Color("#85ddbd")
const DARK = Color("#0e2229")
var chapter = 0
var frequency = 3
var circuit = 0
var heading = Label.new()
var copy = Label.new()
var dial = HSlider.new()
var row = HBoxContainer.new()
var back = Button.new()
var hint = ""
var locked = false
var voice = AudioStreamPlayer.new()

func _ready():
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter=Control.MOUSE_FILTER_STOP
	var bg=ColorRect.new()
	bg.color=Color(.031,.065,.08,.98)
	add_child(bg)
	bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var box=VBoxContainer.new()
	add_child(box)
	box.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	box.offset_left=44
	box.offset_right=-44
	box.offset_top=22
	box.offset_bottom=-16
	box.add_theme_constant_override("separation",6)
	var top=HBoxContainer.new()
	box.add_child(top)
	heading.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	heading.add_theme_font_size_override("font_size",23)
	heading.modulate=PAPER
	top.add_child(heading)
	back.text="Return to platform"
	top.add_child(back)
	style_button(back)
	back.pressed.connect(func(): closed.emit())
	var meter=Control.new()
	meter.custom_minimum_size=Vector2(0,105)
	meter.size_flags_vertical=Control.SIZE_EXPAND_FILL
	meter.mouse_filter=Control.MOUSE_FILTER_IGNORE
	box.add_child(meter)
	meter.draw.connect(draw_instrument.bind(meter))
	dial.min_value=0
	dial.max_value=20
	dial.step=1
	dial.custom_minimum_size.y=34
	box.add_child(dial)
	dial.value_changed.connect(func(v): frequency=int(v); hint=""; refresh())
	copy.autowrap_mode=TextServer.AUTOWRAP_WORD_SMART
	copy.custom_minimum_size.y=85
	copy.add_theme_font_size_override("font_size",20)
	copy.modulate=PAPER
	box.add_child(copy)
	box.add_child(row)
	row.add_theme_constant_override("separation",12)
	add_child(voice)
	voice.stream=preload("res://audio/mara.ogg")
	voice.volume_db=-3
	set_meta("meter",meter)
	hide()

func style_button(b:Button):
	var st=StyleBoxFlat.new()
	st.bg_color=Color("#254047")
	st.border_color=MINT
	st.set_border_width_all(1)
	st.set_corner_radius_all(5)
	b.add_theme_stylebox_override("normal",st)
	b.add_theme_font_size_override("font_size",18)
	b.custom_minimum_size.y=52

func action_button(caption:String, choice:int):
	var b=Button.new()
	b.text=caption
	b.size_flags_horizontal=Control.SIZE_EXPAND_FILL
	style_button(b)
	row.add_child(b)
	b.pressed.connect(choose.bind(choice))

func open_console(index:int):
	chapter=index
	hint=""
	locked=false
	show()
	refresh()

func refresh():
	for child in row.get_children():
		row.remove_child(child)
		child.queue_free()
	dial.visible=chapter==0 and not locked
	dial.set_value_no_signal(frequency)
	match chapter:
		0:
			heading.text="KQR   /   BAND RECEIVER"
			if locked:
				copy.text="MARA · “Light the pier and the quay. Leave the tunnel dark. My red tape is under the bench beside the Saltwater poster. Play it and they'll hear their names.”"
				action_button("Pocket the receiver",3)
			else:
				copy.text="Dad scratched 91.7 into this receiver. Drag the dial until Mara's signal comes through, then lock the channel."
				action_button("−  0.1 MHz",0)
				action_button("Lock channel",1)
				action_button("+  0.1 MHz",2)
		1:
			heading.text="KQR   /   SIGNAL INTERLOCK"
			copy.text="Mara's route needs PIER and QUAY lit, with TUNNEL dark. Each lever flips the lamps printed on it."
			for i in 3: action_button(["Pier + Tunnel","Tunnel","Tunnel + Quay"][i],i)
			action_button("Send route",3)
		2:
			heading.text="FIELD RECORDING   /   00:13"
			copy.text="Dad's voice, thirty years younger. “Inspector, I counted twelve. Your ledger says eleven.” A child gives her name. Then eleven more voices follow. Mara kept the only copy."
			action_button("Take the master tape",0)
		3:
			heading.text="PLATFORM 02   /   DEPARTURE"
			copy.text="Mara holds the carriage door. One lever starts the train. The other sends Dad's tape to every platform speaker. The inspector is listening. You have time for one."
			action_button("Board with Mara",0)
			action_button("Broadcast all twelve names",1)
	if not hint.is_empty(): copy.text=hint
	get_meta("meter").queue_redraw()

func choose(choice:int):
	if not visible:return
	if chapter==0:
		if locked:
			if choice==3: completed.emit(0)
			return
		if choice==1:
			if frequency==17:
				locked=true
				voice.play()
			else: hint="Only static. The scratched frequency reads 91.7 MHz."
		else:
			frequency=clampi(frequency+(1 if choice==2 else -1),0,20)
			hint=""
	elif chapter==1:
		if choice<3:
			circuit ^= [6,2,3][choice]
			hint=""
		elif circuit==5:
			completed.emit(0)
			return
		else: hint="Interlock held. Check the three lamps. The tunnel must stay dark."
	else:
		completed.emit(choice)
		return
	refresh()

func draw_instrument(c:Control):
	var w=c.size.x
	var h=c.size.y
	var font=ThemeDB.fallback_font
	c.draw_rect(Rect2(0,4,w,h-8),DARK)
	if chapter==0:
		var y=h*.64
		for i in 21:
			var x=40+(w-80)*i/20.
			var tall=i%5==0
			c.draw_line(Vector2(x,y),Vector2(x,y+(19 if tall else 8)),PAPER,2)
			if tall:c.draw_string(font,Vector2(x-22,y+39),"%.1f"%(90+i*.1),HORIZONTAL_ALIGNMENT_LEFT,-1,15,PAPER)
		var p=40+(w-80)*frequency/20.
		c.draw_line(Vector2(p,y-28),Vector2(p,y+20),AMBER,4)
		c.draw_string(font,Vector2(24,36),"%.1f MHz   /   SIGNAL %d%%"%[90+frequency*.1,maxi(0,100-absi(frequency-17)*11)],HORIZONTAL_ALIGNMENT_LEFT,-1,22,MINT)
	elif chapter==1:
		for i in 3:
			var pt=Vector2(w*(i+.5)/3,h*.48)
			var on=(circuit & (4>>i))!=0
			c.draw_circle(pt,22,MINT if on else Color("#384b52"))
			c.draw_arc(pt,26,0,TAU,40,PAPER,2,true)
			c.draw_string(font,Vector2(pt.x-80,pt.y+54),["PIER","TUNNEL","QUAY"][i]+("  ON" if on else "  OFF"),HORIZONTAL_ALIGNMENT_CENTER,160,18,PAPER)
	else:
		var center=Vector2(w*.5,h*.5)
		c.draw_rect(Rect2(center-Vector2(100,40),Vector2(200,80)),Color("#a55242"))
		for side in [-1,1]:
			var p=center+Vector2(side*48,0)
			c.draw_circle(p,22,PAPER)
			c.draw_circle(p,9,DARK)
		c.draw_line(center-Vector2(50,-19),center+Vector2(50,19),PAPER,2)
