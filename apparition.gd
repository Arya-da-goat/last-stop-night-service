extends RefCounted

# One vertex-coloured silhouette mesh, shared by all passengers in the final scene.
static func passenger() -> ArrayMesh:
	var surface=SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	var pieces=[
		[Color("#d59b64"),[[.22,.20,.12],[.30,.24,.14],[.85,.17,.12],[1.16,.22,.12],[1.26,.15,.10]]],
		[Color("#f0dcb9"),[[1.23,.075,.075],[1.29,.115,.10],[1.44,.12,.10],[1.51,.085,.075]]],
		[Color("#435659"),[[1.42,.128,.111],[1.52,.126,.11],[1.56,.073,.07]]],
		[Color("#536865"),[[.04,.12,.065],[.25,.115,.09]]]]
	for piece in pieces:
		var rings:Array=piece[1]
		for i in range(rings.size()-1):
			for k in 12:
				for ij in [[i,k],[i+1,k],[i+1,k+1],[i,k],[i+1,k+1],[i,k+1]]:
					var r:Array=rings[ij[0]]
					var a:float=TAU*ij[1]/12.0
					var tint:Color=piece[0]
					surface.set_color(tint.darkened(.18*(1+sin(a))))
					surface.add_vertex(Vector3(r[1]*cos(a),r[0],r[2]*sin(a)))
	var mat=StandardMaterial3D.new()
	mat.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.vertex_color_use_as_albedo=true
	mat.cull_mode=BaseMaterial3D.CULL_DISABLED
	surface.set_material(mat)
	return surface.commit()
