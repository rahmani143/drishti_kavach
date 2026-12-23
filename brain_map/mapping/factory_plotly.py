# import json
# import plotly.graph_objects as go

# # 1. Load the JSON factory map
# with open('mapping\\factory_map.json', 'r') as f:
#     data = json.load(f)

# floor = data['factory_floor']
# width_max = floor['dimensions']['width']
# height_max = floor['dimensions']['height']

# shapes = []
# annotations = []
# door_x = []
# door_y = []
# door_hover_text = []

# # 2. Process rooms and doors
# for room in floor['rooms']:
#     coords = room['coordinates']
#     x_min, y_min = coords['x_min'], coords['y_min']
#     x_max, y_max = coords['x_max'], coords['y_max']
    
#     # Room boundary shape
#     shapes.append(dict(
#         type="rect",
#         x0=x_min, y0=y_min, x1=x_max, y1=y_max,
#         line=dict(color="#2c3e50", width=2),
#         fillcolor="#ecf0f1",
#         opacity=0.7
#     ))
    
#     # Room name label annotation
#     annotations.append(dict(
#         x=(x_min + x_max) / 2,
#         y=(y_min + y_max) / 2,
#         text=f"<b>{room['name']}</b>",
#         showarrow=False,
#         font=dict(size=10, color="#2c3e50")
#     ))
    
#     # Process doors
#     for door in room['doors']:
#         dx = door['position']['x']
#         dy = door['position']['y']
#         door_x.append(dx)
#         door_y.append(dy)
#         door_hover_text.append(
#             f"Door ID: {door['door_id']}<br>"
#             f"Type: {door['type']}<br>"
#             f"Mechanism: {door['opening_mechanism']}<br>"
#             f"Wall: {door['wall']}"
#         )

# # 3. Add doors as an interactive scatter trace
# door_trace = go.Scatter(
#     x=door_x,
#     y=door_y,
#     mode='markers',
#     marker=dict(size=10, color='#e74c3c', line=dict(color='black', width=1)),
#     text=door_hover_text,
#     hoverinfo='text',
#     name='Doors'
# )

# # 4. Configure layout
# fig = go.Figure(data=[door_trace])

# fig.update_layout(
#     title=dict(text="Interactive Factory Floor Map (Plotly)", font=dict(size=16)),
#     shapes=shapes,
#     annotations=annotations,
#     xaxis=dict(range=[0, width_max], title="X Coordinate (meters)", showgrid=True),
#     yaxis=dict(range=[0, height_max], title="Y Coordinate (meters)", showgrid=True, scaleanchor="x", scaleratio=1),
#     width=1100,
#     height=600,
#     template="plotly_white"
# )

# # Render interactive map
# fig.show()










# import json5
# import plotly.graph_objects as go

# # 1. Load the JSONC factory map using json5
# with open('factory_map.jsonc', 'r') as f:
#     data = json5.load(f)

# floor = data['factory_floor']
# width_max = floor['dimensions']['width']
# height_max = floor['dimensions']['height']

# shapes = []
# annotations = []

# door_x, door_y, door_text = [], [], []
# cam_x, cam_y, cam_text = [], [], []
# camera_coords = []

# # 2. Process rooms, doors, and cameras
# for room in floor['rooms']:
#     coords = room['coordinates']
#     x_min, y_min = coords['x_min'], coords['y_min']
#     x_max, y_max = coords['x_max'], coords['y_max']
    
#     # Room boundary shape
#     shapes.append(dict(
#         type="rect",
#         x0=x_min, y0=y_min, x1=x_max, y1=y_max,
#         line=dict(color="#2c3e50", width=2),
#         fillcolor="#ecf0f1",
#         opacity=0.7
#     ))
    
#     # Room name label annotation
#     annotations.append(dict(
#         x=(x_min + x_max) / 2,
#         y=(y_min + y_max) / 2,
#         text=f"<b>{room['name']}</b>",
#         showarrow=False,
#         font=dict(size=10, color="#2c3e50")
#     ))
    
#     # Process doors
#     for door in room['doors']:
#         dx = door['position']['x']
#         dy = door['position']['y']
#         door_x.append(dx)
#         door_y.append(dy)
#         door_text.append(
#             f"<b>Door ID:</b> {door['door_id']}<br>"
#             f"Type: {door['type']}<br>"
#             f"Mechanism: {door.get('opening_mechanism', 'N/A')}<br>"
#             f"Wall: {door['wall']}"
#         )
        
#         # Process cameras
#         for cam in door.get('cameras', []):
#             cx = cam['position']['x']
#             cy = cam['position']['y']
#             camera_coords.append((cx, cy))
#             cam_x.append(cx)
#             cam_y.append(cy)
#             cam_text.append(f"<b>Camera ID:</b> {cam['camera_id']}")

# # 3. Build Mesh Line Coordinates for Plotly (using None breaks between lines)
# mesh_x = []
# mesh_y = []
# for i in range(len(camera_coords)):
#     for j in range(i + 1, len(camera_coords)):
#         mesh_x.extend([camera_coords[i][0], camera_coords[j][0], None])
#         mesh_y.extend([camera_coords[i][1], camera_coords[j][1], None])

# # 4. Create Plotly Traces
# mesh_trace = go.Scatter(
#     x=mesh_x, y=mesh_y,
#     mode='lines',
#     line=dict(color='#3498db', width=0.8, dash='dash'),
#     opacity=0.3,
#     name='Camera Mesh',
#     hoverinfo='none'
# )

# door_trace = go.Scatter(
#     x=door_x, y=door_y,
#     mode='markers+text',
#     text=[d.split('<br>')[0].replace('<b>Door ID:</b> ', '') for d in door_text],
#     textposition='top center',
#     textfont=dict(size=7, color='#c0392b'),
#     marker=dict(size=9, color='#e74c3c', line=dict(color='black', width=1)),
#     hoverinfo='text',
#     hovertext=door_text,
#     name='Doors'
# )

# cam_trace = go.Scatter(
#     x=cam_x, y=cam_y,
#     mode='markers+text',
#     text=[c.replace('<b>Camera ID:</b> ', '') for c in cam_text],
#     textposition='bottom center',
#     textfont=dict(size=7, color='#1b4f72'),
#     marker=dict(size=9, color='#2980b9', symbol='triangle-up', line=dict(color='black', width=1)),
#     hoverinfo='text',
#     hovertext=cam_text,
#     name='Cameras'
# )

# # 5. Configure Layout
# fig = go.Figure(data=[mesh_trace, door_trace, cam_trace])

# fig.update_layout(
#     title=dict(text="Interactive Factory Floor Map with Full Camera Mesh (Plotly)", font=dict(size=16)),
#     shapes=shapes,
#     annotations=annotations,
#     xaxis=dict(range=[-20, width_max + 20], title="X Coordinate (meters)", showgrid=True),
#     yaxis=dict(range=[-20, height_max + 20], title="Y Coordinate (meters)", showgrid=True, scaleanchor="x", scaleratio=1),
#     width=1100,
#     height=650,
#     template="plotly_white"
# )

# # Render interactive map in browser
# fig.show()
















# import json5
# import math
# import plotly.graph_objects as go

# # 1. Load the JSONC factory map using json5
# with open('factory_map.jsonc', 'r') as f:
#   data = json5.load(f)

# floor = data['factory_floor']
# width_max = floor['dimensions']['width']
# height_max = floor['dimensions']['height']

# shapes = []
# annotations = []

# door_x, door_y, door_text = [], [], []
# cam_x, cam_y, cam_text = [], [], []
# camera_coords = []

# # 2. Process rooms, doors, and cameras
# for room in floor['rooms']:
#   coords = room['coordinates']
#   x_min, y_min = coords['x_min'], coords['y_min']
#   x_max, y_max = coords['x_max'], coords['y_max']

#   shapes.append(dict(
#       type='rect',
#       x0=x_min,
#       y0=y_min,
#       x1=x_max,
#       y1=y_max,
#       line=dict(color='#2c3e50', width=2),
#       fillcolor='#ecf0f1',
#       opacity=0.7,
#   ))

#   annotations.append(dict(
#       x=(x_min + x_max) / 2,
#       y=(y_min + y_max) / 2,
#       text=f"<b>{room['name']}</b>",
#       showarrow=False,
#       font=dict(size=10, color='#2c3e50'),
#   ))

#   for door in room['doors']:
#     dx, dy = door['position']['x'], door['position']['y']
#     door_x.append(dx)
#     door_y.append(dy)
#     door_text.append(
#         f'<b>Door ID:</b> {door["door_id"]}<br>Type: {door["type"]}<br>Wall:'
#         f' {door["wall"]}'
#     )

#     for cam in door.get('cameras', []):
#       cx = cam['position']['x']
#       cy = cam['position']['y']
#       camera_coords.append((cx, cy))
#       cam_x.append(cx)
#       cam_y.append(cy)
#       cam_text.append(f'<b>Camera ID:</b> {cam["camera_id"]}')

# # 3. Generate Closed Loop + 3-Nearest Neighbor Edges
# edges = set()
# n = len(camera_coords)

# if n > 0:
#   cx_mean = sum(c[0] for c in camera_coords) / n
#   cy_mean = sum(c[1] for c in camera_coords) / n


#   def angle_from_centroid(cam):
#     return math.atan2(cam[1] - cy_mean, cam[0] - cx_mean)


#   sorted_indices = sorted(range(n), key=lambda i: angle_from_centroid(camera_coords[i]))

#   # Closed loop perimeter edges
#   for i in range(n):
#     idx1 = sorted_indices[i]
#     idx2 = sorted_indices[(i + 1) % n]
#     edges.add(tuple(sorted((idx1, idx2))))

#   # 3-Nearest neighbor edges
#   for i, (x1, y1) in enumerate(camera_coords):
#     distances = []
#     for j, (x2, y2) in enumerate(camera_coords):
#       if i != j:
#         dist = math.hypot(x2 - x1, y2 - y1)
#         distances.append((dist, j))
#     distances.sort(key=lambda item: item[0])
#     for _, j in distances[:3]:
#       edges.add(tuple(sorted((i, j))))

# # Build line coordinates for Plotly
# mesh_x = []
# mesh_y = []
# for i, j in edges:
#   mesh_x.extend([camera_coords[i][0], camera_coords[j][0], None])
#   mesh_y.extend([camera_coords[i][1], camera_coords[j][1], None])

# # 4. Create Plotly Traces
# mesh_trace = go.Scatter(
#     x=mesh_x,
#     y=mesh_y,
#     mode='lines',
#     line=dict(color='#3498db', width=1.5, dash='dash'),
#     opacity=0.7,
#     name='Closed Loop + 3-NN Network',
#     hoverinfo='none',
# )

# door_trace = go.Scatter(
#     x=door_x,
#     y=door_y,
#     mode='markers+text',
#     text=[d.split('<br>')[0].replace('<b>Door ID:</b> ', '') for d in door_text],
#     textposition='top center',
#     textfont=dict(size=7, color='#c0392b'),
#     marker=dict(size=9, color='#e74c3c', line=dict(color='black', width=1)),
#     hoverinfo='text',
#     hovertext=door_text,
#     name='Doors',
# )

# cam_trace = go.Scatter(
#     x=cam_x,
#     y=cam_y,
#     mode='markers+text',
#     text=[c.replace('<b>Camera ID:</b> ', '') for c in cam_text],
#     textposition='bottom center',
#     textfont=dict(size=7, color='#1b4f72'),
#     marker=dict(
#         size=9,
#         color='#2980b9',
#         symbol='triangle-up',
#         line=dict(color='black', width=1),
#     ),
#     hoverinfo='text',
#     hovertext=cam_text,
#     name='Cameras',
# )

# # 5. Configure Layout
# fig = go.Figure(data=[mesh_trace, door_trace, cam_trace])

# fig.update_layout(
#     title=dict(
#         text=(
#             'Interactive Factory Map with Closed Loop & 3-NN Camera Chain'
#             ' (Plotly)'
#         ),
#         font=dict(size=16),
#     ),
#     shapes=shapes,
#     annotations=annotations,
#     xaxis=dict(
#         range=[-30, width_max + 30], title='X Coordinate (meters)', showgrid=True
#     ),
#     yaxis=dict(
#         range=[-30, height_max + 30],
#         title='Y Coordinate (meters)',
#         showgrid=True,
#         scaleanchor='x',
#         scaleratio=1,
#     ),
#     width=1100,
#     height=650,
#     template='plotly_white',
# )

# fig.show()












# import json5
# import math
# import plotly.graph_objects as go

# # 1. Load the JSONC factory map using json5
# with open('factory_map.jsonc', 'r') as f:
#     data = json5.load(f)

# floor = data['factory_floor']
# width_max = floor['dimensions']['width']
# height_max = floor['dimensions']['height']

# shapes = []
# annotations = []

# door_x, door_y, door_text = [], [], []
# cam_x, cam_y, cam_text = [], [], []
# cameras = []  # Stores dicts with id and position

# # 2. Process rooms, doors, and cameras
# for room in floor['rooms']:
#     coords = room['coordinates']
#     x_min, y_min = coords['x_min'], coords['y_min']
#     x_max, y_max = coords['x_max'], coords['y_max']
    
#     shapes.append(dict(
#         type="rect",
#         x0=x_min, y0=y_min, x1=x_max, y1=y_max,
#         line=dict(color="#2c3e50", width=2),
#         fillcolor="#ecf0f1",
#         opacity=0.7
#     ))
    
#     annotations.append(dict(
#         x=(x_min + x_max) / 2,
#         y=(y_min + y_max) / 2,
#         text=f"<b>{room['name']}</b>",
#         showarrow=False,
#         font=dict(size=10, color="#2c3e50")
#     ))
    
#     for door in room['doors']:
#         dx, dy = door['position']['x'], door['position']['y']
#         door_x.append(dx)
#         door_y.append(dy)
#         door_text.append(
#             f"<b>Door ID:</b> {door['door_id']}<br>"
#             f"Type: {door['type']}<br>"
#             f"Wall: {door['wall']}"
#         )
        
#         for cam in door.get('cameras', []):
#             cx = cam['position']['x']
#             cy = cam['position']['y']
#             cameras.append({
#                 "id": cam['camera_id'],
#                 "x": cx,
#                 "y": cy
#             })
#             cam_x.append(cx)
#             cam_y.append(cy)
#             cam_text.append(f"<b>Camera ID:</b> {cam['camera_id']}")

# # 3. Generate Closed Loop + 3-Nearest Neighbor Edges with Metadata
# edges = set()
# n = len(cameras)

# if n > 0:
#     cx_mean = sum(c["x"] for c in cameras) / n
#     cy_mean = sum(c["y"] for c in cameras) / n
    
#     def angle_from_centroid(cam):
#         return math.atan2(cam["y"] - cy_mean, cam["x"] - cx_mean)
    
#     sorted_indices = sorted(range(n), key=lambda i: angle_from_centroid(cameras[i]))
    
#     # Closed loop perimeter edges
#     for i in range(n):
#         idx1 = sorted_indices[i]
#         idx2 = sorted_indices[(i + 1) % n]
#         edges.add(tuple(sorted((idx1, idx2))))
        
#     # 3-Nearest neighbor edges
#     for i, cam1 in enumerate(cameras):
#         distances = []
#         for j, cam2 in enumerate(cameras):
#             if i != j:
#                 dist = math.hypot(cam2["x"] - cam1["x"], cam2["y"] - cam1["y"])
#                 distances.append((dist, j))
#         distances.sort(key=lambda item: item[0])
#         for _, j in distances[:3]:
#             edges.add(tuple(sorted((i, j))))

# # 4. Create Plotly Figure
# fig = go.Figure()

# # Add individual line traces for each connection so they highlight and show tooltips independently
# for i, j in edges:
#     c1 = cameras[i]
#     c2 = cameras[j]
#     fig.add_trace(go.Scatter(
#         x=[c1["x"], c2["x"]],
#         y=[c1["y"], c2["y"]],
#         mode='lines',
#         line=dict(color='#3498db', width=1.5, dash='dash'),
#         opacity=0.7,
#         hoverinfo='text',
#         hovertext=f"<b>Network Link</b><br>From: {c1['id']}<br>To: {c2['id']}",
#         showlegend=False
#     ))

# # Add Doors trace
# door_trace = go.Scatter(
#     x=door_x, y=door_y,
#     mode='markers+text',
#     text=[d.split('<br>')[0].replace('<b>Door ID:</b> ', '') for d in door_text],
#     textposition='top center',
#     textfont=dict(size=7, color='#c0392b'),
#     marker=dict(size=9, color='#e74c3c', line=dict(color='black', width=1)),
#     hoverinfo='text',
#     hovertext=door_text,
#     name='Doors'
# )

# # Add Cameras trace
# cam_trace = go.Scatter(
#     x=cam_x, y=cam_y,
#     mode='markers+text',
#     text=[c.replace('<b>Camera ID:</b> ', '') for c in cam_text],
#     textposition='bottom center',
#     textfont=dict(size=7, color='#1b4f72'),
#     marker=dict(size=9, color='#2980b9', symbol='triangle-up', line=dict(color='black', width=1)),
#     hoverinfo='text',
#     hovertext=cam_text,
#     name='Cameras'
# )

# fig.add_trace(door_trace)
# fig.add_trace(cam_trace)

# # 5. Configure Layout
# fig.update_layout(
#     title=dict(text="Interactive Factory Map with Hoverable Camera Links (Plotly)", font=dict(size=16)),
#     shapes=shapes,
#     annotations=annotations,
#     xaxis=dict(range=[-30, width_max + 30], title="X Coordinate (meters)", showgrid=True),
#     yaxis=dict(range=[-30, height_max + 30], title="Y Coordinate (meters)", showgrid=True, scaleanchor="x", scaleratio=1),
#     width=1100,
#     height=650,
#     template="plotly_white"
# )

# fig.show()












# edits from here for more conplex camera network visualization with hoverable edges and metadata















# import json5
# import math
# import plotly.graph_objects as go
# from dash import Dash, dcc, html, Input, Output, callback

# # ------------------------------------------------------------------
# # 1. Load data
# # ------------------------------------------------------------------
# with open('factory_map.jsonc', 'r') as f:
#     data = json5.load(f)

# floor = data['factory_floor']
# width_max = floor['dimensions']['width']
# height_max = floor['dimensions']['height']

# shapes = []
# annotations = []

# door_x, door_y, door_text = [], [], []
# cam_x, cam_y, cam_text = [], [], []
# camera_coords = []
# camera_ids = []          # NEW: keep IDs alongside coordinates

# # ------------------------------------------------------------------
# # 2. Process rooms, doors, cameras
# # ------------------------------------------------------------------
# for room in floor['rooms']:
#     coords = room['coordinates']
#     x_min, y_min = coords['x_min'], coords['y_min']
#     x_max, y_max = coords['x_max'], coords['y_max']

#     shapes.append(dict(
#         type='rect',
#         x0=x_min, y0=y_min, x1=x_max, y1=y_max,
#         line=dict(color='#2c3e50', width=2),
#         fillcolor='#ecf0f1',
#         opacity=0.7,
#     ))

#     annotations.append(dict(
#         x=(x_min + x_max) / 2,
#         y=(y_min + y_max) / 2,
#         text=f"<b>{room['name']}</b>",
#         showarrow=False,
#         font=dict(size=10, color='#2c3e50'),
#     ))

#     for door in room['doors']:
#         dx, dy = door['position']['x'], door['position']['y']
#         door_x.append(dx)
#         door_y.append(dy)
#         door_text.append(
#             f'<b>Door ID:</b> {door["door_id"]}<br>Type: {door["type"]}<br>Wall: {door["wall"]}'
#         )

#         for cam in door.get('cameras', []):
#             cx = cam['position']['x']
#             cy = cam['position']['y']
#             camera_coords.append((cx, cy))
#             camera_ids.append(cam['camera_id'])
#             cam_x.append(cx)
#             cam_y.append(cy)
#             cam_text.append(f'<b>Camera ID:</b> {cam["camera_id"]}')

# # ------------------------------------------------------------------
# # 3. Build edges (closed loop + 3-NN)
# # ------------------------------------------------------------------
# edges = set()
# n = len(camera_coords)

# if n > 0:
#     cx_mean = sum(c[0] for c in camera_coords) / n
#     cy_mean = sum(c[1] for c in camera_coords) / n

#     def angle_from_centroid(cam):
#         return math.atan2(cam[1] - cy_mean, cam[0] - cx_mean)

#     sorted_indices = sorted(range(n), key=lambda i: angle_from_centroid(camera_coords[i]))

#     # Closed loop
#     for i in range(n):
#         idx1 = sorted_indices[i]
#         idx2 = sorted_indices[(i + 1) % n]
#         edges.add(tuple(sorted((idx1, idx2))))

#     # 3-NN
#     for i, (x1, y1) in enumerate(camera_coords):
#         distances = []
#         for j, (x2, y2) in enumerate(camera_coords):
#             if i != j:
#                 distances.append((math.hypot(x2 - x1, y2 - y1), j))
#         distances.sort(key=lambda t: t[0])
#         for _, j in distances[:3]:
#             edges.add(tuple(sorted((i, j))))

# edges = sorted(edges)   # deterministic order

# # ------------------------------------------------------------------
# # 4. Static traces (rooms/doors/cameras) — same as before
# # ------------------------------------------------------------------
# door_trace = go.Scatter(
#     x=door_x, y=door_y,
#     mode='markers+text',
#     text=[d.split('<br>')[0].replace('<b>Door ID:</b> ', '') for d in door_text],
#     textposition='top center',
#     textfont=dict(size=7, color='#c0392b'),
#     marker=dict(size=9, color='#e74c3c', line=dict(color='black', width=1)),
#     hoverinfo='text',
#     hovertext=door_text,
#     name='Doors',
# )

# cam_trace = go.Scatter(
#     x=cam_x, y=cam_y,
#     mode='markers+text',
#     text=[c.replace('<b>Camera ID:</b> ', '') for c in cam_text],
#     textposition='bottom center',
#     textfont=dict(size=7, color='#1b4f72'),
#     marker=dict(size=9, color='#2980b9', symbol='triangle-up',
#                 line=dict(color='black', width=1)),
#     hoverinfo='text',
#     hovertext=cam_text,
#     name='Cameras',
# )

# # ------------------------------------------------------------------
# # 5. Per-edge traces
# # ------------------------------------------------------------------
# # Style constants
# FAINT_COLOR  = '#a9cce3'   # pale blue
# FAINT_WIDTH  = 1.5
# FAINT_DASH   = 'dash'
# FAINT_OPACITY = 0.55

# HOT_COLOR    = '#1a5276'   # dark navy
# HOT_WIDTH    = 4
# HOT_DASH     = 'solid'
# HOT_OPACITY  = 1.0

# def edge_hover_text(i, j):
#     xi, yi = camera_coords[i]
#     xj, yj = camera_coords[j]
#     return (
#         f'<b>Connection</b><br>'
#         f'Camera {camera_ids[i]} ({xi:.1f}, {yi:.1f})'
#         f' &nbsp;↔&nbsp; '
#         f'Camera {camera_ids[j]} ({xj:.1f}, {yj:.1f})'
#     )

# def build_edge_traces(hot_edge=None):
#     traces = []
#     for (i, j) in edges:
#         xi, yi = camera_coords[i]
#         xj, yj = camera_coords[j]
#         is_hot = (hot_edge is not None and (i, j) == hot_edge)

#         # Visible line (unchanged)
#         traces.append(go.Scatter(
#             x=[xi, xj, None],
#             y=[yi, yj, None],
#             mode='lines',
#             line=dict(
#                 color=HOT_COLOR if is_hot else FAINT_COLOR,
#                 width=HOT_WIDTH if is_hot else FAINT_WIDTH,
#                 dash=HOT_DASH if is_hot else FAINT_DASH,
#             ),
#             opacity=HOT_OPACITY if is_hot else FAINT_OPACITY,
#             hoverinfo='none',
#             showlegend=False,
#             name=f'edge-{i}-{j}',
#         ))

#         # Invisible but vertex-dense hit line — split into 20 small segments
#         # so the hover engine has data points all along the way.
#         K = 20
#         hx, hy = [], []
#         for t in range(K + 1):
#             f = t / K
#             hx.append(xi + (xj - xi) * f)
#             hy.append(yi + (yj - yi) * f)
#         traces.append(go.Scatter(
#             x=hx,
#             y=hy,
#             mode='lines',
#             line=dict(color='rgba(0,0,0,0)', width=18),
#             hoverinfo='text',
#             hovertext=edge_hover_text(i, j),
#             showlegend=False,
#             name=f'hit-{i}-{j}',
#         ))
#     return traces

# # ------------------------------------------------------------------
# # 6. Build the figure ONCE, keep it as a module-level object.
# # ------------------------------------------------------------------
# # We need to know, for each edge k, which trace indices belong to it.
# # Order produced by build_edge_traces(): for each edge k:
# #   visible line trace  -> index 2*k
# #   hit trace           -> index 2*k + 1
# # Then door_trace and cam_trace are appended at the end.
# EDGE_COUNT   = len(edges)
# DOOR_INDEX   = 2 * EDGE_COUNT
# CAM_INDEX    = 2 * EDGE_COUNT + 1

# # Pre-compute the hover text for every edge so we don't recompute in callbacks.
# EDGE_HOVER_TEXTS = [edge_hover_text(i, j) for (i, j) in edges]

# # Build the initial figure (nothing hot).
# BASE_TRACES = build_edge_traces(hot_edge=None)

# FIG = go.Figure(data=BASE_TRACES + [door_trace, cam_trace])
# FIG.update_layout(
#     title=dict(
#         text='Interactive Factory Map — Hover a Connection to Highlight It',
#         font=dict(size=16),
#     ),
#     shapes=shapes,
#     annotations=annotations,
#     xaxis=dict(range=[-30, width_max + 30],
#                title='X Coordinate (meters)', showgrid=True),
#     yaxis=dict(range=[-30, height_max + 30],
#                title='Y Coordinate (meters)', showgrid=True,
#                scaleanchor='x', scaleratio=1),
#     template='plotly_white',
#     hovermode='closest',
#     margin=dict(l=60, r=30, t=60, b=50),
# )

# # ------------------------------------------------------------------
# # 7. Dash app + controls
# # ------------------------------------------------------------------
# app = Dash(__name__)

# app.layout = html.Div([
#     html.Div([
#         dcc.Checklist(
#             id='visibility-toggles',
#             options=[
#                 {'label': ' Show mesh',    'value': 'mesh'},
#                 {'label': ' Show doors',   'value': 'doors'},
#                 {'label': ' Show cameras', 'value': 'cameras'},
#             ],
#             value=['mesh', 'doors', 'cameras'],   # all on by default
#             inline=True,
#             style={'fontFamily': 'sans-serif', 'fontSize': '13px',
#                    'padding': '8px 4px'},
#         ),
#     ]),
#     dcc.Graph(
#         id='factory-map',
#         figure=FIG,
#         style={'width': '1100px', 'height': '650px'},
#         config={'displayModeBar': True},
#         clear_on_unhover=True,     # important: clears hoverData when cursor leaves
#     ),
# ])

# # ------------------------------------------------------------------
# # 8. Callback: restyle only the two affected edges (no full rebuild).
# # ------------------------------------------------------------------
# _last_hot = {'idx': None}     # remembers which edge was hot last time

# def _set_edge_style(fig, k, hot):
#     """Mutate fig in place: restyle the visible line trace of edge k."""
#     vis_idx = 2 * k
#     fig.data[vis_idx].line.color   = HOT_COLOR   if hot else FAINT_COLOR
#     fig.data[vis_idx].line.width   = HOT_WIDTH   if hot else FAINT_WIDTH
#     fig.data[vis_idx].line.dash    = HOT_DASH    if hot else FAINT_DASH
#     fig.data[vis_idx].opacity      = HOT_OPACITY if hot else FAINT_OPACITY

# @callback(
#     Output('factory-map', 'figure'),
#     Input('factory-map', 'hoverData'),
#     prevent_initial_call=True,
# )
# def highlight_edge(hover_data):
#     # Find which edge (if any) the cursor is over. Only 'hit' traces (odd
#     # indices within [0, 2*EDGE_COUNT)) count.
#     hot_k = None
#     if hover_data and hover_data.get('points'):
#         cn = hover_data['points'][0].get('curveNumber')
#         if cn is not None and 0 <= cn < 2 * EDGE_COUNT and cn % 2 == 1:
#             hot_k = cn // 2

#     # Nothing changed? Do nothing at all.
#     if hot_k == _last_hot['idx']:
#         # Returning the same figure reference is a no-op; returning None
#         # would error. Use dash.no_update.
#         from dash import no_update
#         return no_update

#     # Un-highlight the previously hot edge, highlight the new one.
#     if _last_hot['idx'] is not None:
#         _set_edge_style(FIG, _last_hot['idx'], hot=False)
#     if hot_k is not None:
#         _set_edge_style(FIG, hot_k, hot=True)
#     _last_hot['idx'] = hot_k

#     return FIG

# # ------------------------------------------------------------------
# # 9. Callback: visibility toggles (mesh / doors / cameras)
# # ------------------------------------------------------------------
# @callback(
#     Output('factory-map', 'figure', allow_duplicate=True),
#     Input('visibility-toggles', 'value'),
#     prevent_initial_call=True,
# )
# def toggle_visibility(selected):
#     show_mesh    = 'mesh'    in selected
#     show_doors   = 'doors'   in selected
#     show_cameras = 'cameras' in selected

#     # Mesh: toggle BOTH the visible line and the hit trace of each edge.
#     for k in range(EDGE_COUNT):
#         FIG.data[2 * k].visible     = show_mesh       # visible line
#         FIG.data[2 * k + 1].visible = show_mesh       # hit target

#     FIG.data[DOOR_INDEX].visible = show_doors
#     FIG.data[CAM_INDEX].visible  = show_cameras
#     return FIG

# if __name__ == '__main__':
#     app.run(debug=True)























# import json5
# import math
# import plotly.graph_objects as go
# from dash import Dash, dcc, html, Input, Output, callback, no_update

# # ------------------------------------------------------------------
# # 1. Load data
# # ------------------------------------------------------------------
# with open('factory_map.jsonc', 'r') as f:
#     data = json5.load(f)

# floor = data['factory_floor']
# width_max = floor['dimensions']['width']
# height_max = floor['dimensions']['height']

# shapes = []
# annotations = []

# door_x, door_y, door_text = [], [], []
# cam_x, cam_y, cam_text = [], [], []
# camera_coords = []
# camera_ids = []

# # ------------------------------------------------------------------
# # 2. Process rooms, doors, cameras
# # ------------------------------------------------------------------
# for room in floor['rooms']:
#     coords = room['coordinates']
#     x_min, y_min = coords['x_min'], coords['y_min']
#     x_max, y_max = coords['x_max'], coords['y_max']

#     shapes.append(dict(
#         type='rect',
#         x0=x_min, y0=y_min, x1=x_max, y1=y_max,
#         line=dict(color='#2c3e50', width=2),
#         fillcolor='#ecf0f1',
#         opacity=0.7,
#     ))

#     annotations.append(dict(
#         x=(x_min + x_max) / 2,
#         y=(y_min + y_max) / 2,
#         text=f"<b>{room['name']}</b>",
#         showarrow=False,
#         font=dict(size=10, color='#2c3e50'),
#     ))

#     for door in room['doors']:
#         dx, dy = door['position']['x'], door['position']['y']
#         door_x.append(dx)
#         door_y.append(dy)
#         door_text.append(
#             f'<b>Door ID:</b> {door["door_id"]}<br>Type: {door["type"]}<br>Wall: {door["wall"]}'
#         )

#         for cam in door.get('cameras', []):
#             cx = cam['position']['x']
#             cy = cam['position']['y']
#             camera_coords.append((cx, cy))
#             camera_ids.append(cam['camera_id'])
#             cam_x.append(cx)
#             cam_y.append(cy)
#             cam_text.append(f'<b>Camera ID:</b> {cam["camera_id"]}')

# # ------------------------------------------------------------------
# # 3. Build edges (closed loop + 3-NN)
# # ------------------------------------------------------------------
# edges = set()
# n = len(camera_coords)

# if n > 0:
#     cx_mean = sum(c[0] for c in camera_coords) / n
#     cy_mean = sum(c[1] for c in camera_coords) / n

#     def angle_from_centroid(cam):
#         return math.atan2(cam[1] - cy_mean, cam[0] - cx_mean)

#     sorted_indices = sorted(range(n), key=lambda i: angle_from_centroid(camera_coords[i]))

#     for i in range(n):
#         idx1 = sorted_indices[i]
#         idx2 = sorted_indices[(i + 1) % n]
#         edges.add(tuple(sorted((idx1, idx2))))

#     for i, (x1, y1) in enumerate(camera_coords):
#         distances = []
#         for j, (x2, y2) in enumerate(camera_coords):
#             if i != j:
#                 distances.append((math.hypot(x2 - x1, y2 - y1), j))
#         distances.sort(key=lambda t: t[0])
#         for _, j in distances[:3]:
#             edges.add(tuple(sorted((i, j))))

# edges = sorted(edges)

# # ------------------------------------------------------------------
# # 4. Static traces — with legend groups so they can be toggled natively
# # ------------------------------------------------------------------
# door_trace = go.Scatter(
#     x=door_x, y=door_y,
#     mode='markers+text',
#     text=[d.split('<br>')[0].replace('<b>Door ID:</b> ', '') for d in door_text],
#     textposition='top center',
#     textfont=dict(size=7, color='#c0392b'),
#     marker=dict(size=9, color='#e74c3c', line=dict(color='black', width=1)),
#     hoverinfo='text',
#     hovertext=door_text,
#     name='Doors',
#     legendgroup='Doors',
#     showlegend=True,
# )

# cam_trace = go.Scatter(
#     x=cam_x, y=cam_y,
#     mode='markers+text',
#     text=[c.replace('<b>Camera ID:</b> ', '') for c in cam_text],
#     textposition='bottom center',
#     textfont=dict(size=7, color='#1b4f72'),
#     marker=dict(size=9, color='#2980b9', symbol='triangle-up',
#                 line=dict(color='black', width=1)),
#     hoverinfo='text',
#     hovertext=cam_text,
#     name='Cameras',
#     legendgroup='Cameras',
#     showlegend=True,
# )

# # ------------------------------------------------------------------
# # 5. Per-edge traces
# #    - Vertex-dense invisible hit line (21 points) so hover wins mid-segment.
# #    - All edges share legendgroup='Mesh'; only the first shows in legend.
# # ------------------------------------------------------------------
# FAINT_COLOR   = '#a9cce3'
# FAINT_WIDTH   = 1.5
# FAINT_DASH    = 'dash'
# FAINT_OPACITY = 0.55

# HOT_COLOR   = '#1a5276'
# HOT_WIDTH   = 4
# HOT_DASH    = 'solid'
# HOT_OPACITY = 1.0

# HIT_WIDTH  = 18      # invisible hit line thickness (px)
# HIT_SEGMENTS = 20    # sub-segments per edge for dense hover coverage

# def edge_hover_text(i, j):
#     xi, yi = camera_coords[i]
#     xj, yj = camera_coords[j]
#     return (
#         f'<b>Connection</b><br>'
#         f'Camera {camera_ids[i]} ({xi:.1f}, {yi:.1f})'
#         f' &nbsp;↔&nbsp; '
#         f'Camera {camera_ids[j]} ({xj:.1f}, {yj:.1f})'
#     )

# def build_edge_traces(hot_edge=None):
#     traces = []
#     for idx, (i, j) in enumerate(edges):
#         xi, yi = camera_coords[i]
#         xj, yj = camera_coords[j]
#         is_hot = (hot_edge is not None and (i, j) == hot_edge)
#         is_first = (idx == 0)

#         # --- visible line ---
#                 traces.append(go.Scatter(
#             x=hx,
#             y=hy,
#             mode='lines',
#             line=dict(color='rgba(0,0,0,0)', width=HIT_WIDTH),
#             hoverinfo='text',
#             hovertext=edge_hover_text(i, j),
#             hoverlabel=dict(
#                 bgcolor='#1a5276',          # dark navy box (matches hot line)
#                 bordercolor='#1a5276',
#                 font=dict(color='white', size=12),
#             ),
#             showlegend=False,
#             legendgroup='Mesh',
#             name=f'hit-{i}-{j}',
#         ))

#         # --- vertex-dense invisible hit line ---
#         hx, hy = [], []
#         for t in range(HIT_SEGMENTS + 1):
#             f = t / HIT_SEGMENTS
#             hx.append(xi + (xj - xi) * f)
#             hy.append(yi + (yj - yi) * f)
#         traces.append(go.Scatter(
#             x=hx,
#             y=hy,
#             mode='lines',
#             line=dict(color='rgba(0,0,0,0)', width=HIT_WIDTH),
#             hoverinfo='text',
#             hovertext=edge_hover_text(i, j),
#             showlegend=False,
#             legendgroup='Mesh',
#             name=f'hit-{i}-{j}',
#         ))
#     return traces

# # ------------------------------------------------------------------
# # 6. Build the figure once
# # ------------------------------------------------------------------
# EDGE_COUNT = len(edges)
# DOOR_INDEX = 2 * EDGE_COUNT
# CAM_INDEX  = 2 * EDGE_COUNT + 1

# BASE_TRACES = build_edge_traces(hot_edge=None)

# FIG = go.Figure(data=BASE_TRACES + [door_trace, cam_trace])
# FIG.update_layout(
#     title=dict(
#         text='Interactive Factory Map — Hover a Connection to Highlight It',
#         font=dict(size=16),
#     ),
#     shapes=shapes,
#     annotations=annotations,
#     xaxis=dict(range=[-30, width_max + 30],
#                title='X Coordinate (meters)', showgrid=True),
#     yaxis=dict(range=[-30, height_max + 30],
#                title='Y Coordinate (meters)', showgrid=True,
#                scaleanchor='x', scaleratio=1),
#     template='plotly_white',
#     hovermode='closest',
#     margin=dict(l=60, r=30, t=60, b=50),
#     uirevision='factory-map',   # preserve client-side UI (incl. legend toggles)
#     legend=dict(
#         orientation='h',
#         yanchor='bottom', y=1.02,
#         xanchor='right',  x=1,
#     ),
# )

# # ------------------------------------------------------------------
# # 7. Dash app
# # ------------------------------------------------------------------
# app = Dash(__name__)

# app.layout = html.Div([
#     dcc.Graph(
#         id='factory-map',
#         figure=FIG,
#         style={'width': '1100px', 'height': '650px'},
#         config={'displayModeBar': True},
#         clear_on_unhover=True,
#     ),
# ])

# # ------------------------------------------------------------------
# # 8. Hover callback — restyle only the two affected edges.
# # ------------------------------------------------------------------
# _last_hot = {'idx': None}

# def _set_edge_style(fig, k, hot):
#     vis_idx = 2 * k
#     fig.data[vis_idx].line.color = HOT_COLOR   if hot else FAINT_COLOR
#     fig.data[vis_idx].line.width = HOT_WIDTH   if hot else FAINT_WIDTH
#     fig.data[vis_idx].line.dash  = HOT_DASH    if hot else FAINT_DASH
#     fig.data[vis_idx].opacity    = HOT_OPACITY if hot else FAINT_OPACITY

# @callback(
#     Output('factory-map', 'figure'),
#     Input('factory-map', 'hoverData'),
#     prevent_initial_call=True,
# )
# def highlight_edge(hover_data):
#     hot_k = None
#     if hover_data and hover_data.get('points'):
#         cn = hover_data['points'][0].get('curveNumber')
#         if cn is not None and 0 <= cn < 2 * EDGE_COUNT and cn % 2 == 1:
#             hot_k = cn // 2

#     if hot_k == _last_hot['idx']:
#         return no_update

#     if _last_hot['idx'] is not None:
#         _set_edge_style(FIG, _last_hot['idx'], hot=False)
#     if hot_k is not None:
#         _set_edge_style(FIG, hot_k, hot=True)
#     _last_hot['idx'] = hot_k

#     return FIG

# if __name__ == '__main__':
#     app.run(debug=True)



















# import json5
# import math
# import plotly.graph_objects as go
# from dash import Dash, dcc, html, Input, Output, callback, no_update

# # ------------------------------------------------------------------
# # 1. Load data
# # ------------------------------------------------------------------
# with open('factory_map.jsonc', 'r') as f:
#     data = json5.load(f)

# floor = data['factory_floor']
# width_max = floor['dimensions']['width']
# height_max = floor['dimensions']['height']

# shapes = []
# annotations = []

# door_x, door_y, door_text = [], [], []
# cam_x, cam_y, cam_text = [], [], []
# camera_coords = []
# camera_ids = []

# # ------------------------------------------------------------------
# # 2. Process rooms, doors, cameras
# # ------------------------------------------------------------------
# for room in floor['rooms']:
#     coords = room['coordinates']
#     x_min, y_min = coords['x_min'], coords['y_min']
#     x_max, y_max = coords['x_max'], coords['y_max']

#     shapes.append(dict(
#         type='rect',
#         x0=x_min, y0=y_min, x1=x_max, y1=y_max,
#         line=dict(color='#2c3e50', width=2),
#         fillcolor='#ecf0f1',
#         opacity=0.7,
#     ))

#     annotations.append(dict(
#         x=(x_min + x_max) / 2,
#         y=(y_min + y_max) / 2,
#         text=f"<b>{room['name']}</b>",
#         showarrow=False,
#         font=dict(size=10, color='#2c3e50'),
#     ))

#     for door in room['doors']:
#         dx, dy = door['position']['x'], door['position']['y']
#         door_x.append(dx)
#         door_y.append(dy)
#         door_text.append(
#             f'<b>Door ID:</b> {door["door_id"]}<br>Type: {door["type"]}<br>Wall: {door["wall"]}'
#         )

#         for cam in door.get('cameras', []):
#             cx = cam['position']['x']
#             cy = cam['position']['y']
#             camera_coords.append((cx, cy))
#             camera_ids.append(cam['camera_id'])
#             cam_x.append(cx)
#             cam_y.append(cy)
#             cam_text.append(f'<b>Camera ID:</b> {cam["camera_id"]}')

# # ------------------------------------------------------------------
# # 3. Build edges (closed loop + 3-NN)
# # ------------------------------------------------------------------
# edges = set()
# n = len(camera_coords)

# if n > 0:
#     cx_mean = sum(c[0] for c in camera_coords) / n
#     cy_mean = sum(c[1] for c in camera_coords) / n

#     def angle_from_centroid(cam):
#         return math.atan2(cam[1] - cy_mean, cam[0] - cx_mean)

#     sorted_indices = sorted(range(n), key=lambda i: angle_from_centroid(camera_coords[i]))

#     for i in range(n):
#         idx1 = sorted_indices[i]
#         idx2 = sorted_indices[(i + 1) % n]
#         edges.add(tuple(sorted((idx1, idx2))))

#     for i, (x1, y1) in enumerate(camera_coords):
#         distances = []
#         for j, (x2, y2) in enumerate(camera_coords):
#             if i != j:
#                 distances.append((math.hypot(x2 - x1, y2 - y1), j))
#         distances.sort(key=lambda t: t[0])
#         for _, j in distances[:3]:
#             edges.add(tuple(sorted((i, j))))

# edges = sorted(edges)

# # ------------------------------------------------------------------
# # 4. Static traces — with legend groups so they can be toggled natively
# # ------------------------------------------------------------------
# door_trace = go.Scatter(
#     x=door_x, y=door_y,
#     mode='markers+text',
#     text=[d.split('<br>')[0].replace('<b>Door ID:</b> ', '') for d in door_text],
#     textposition='top center',
#     textfont=dict(size=7, color='#c0392b'),
#     marker=dict(size=9, color='#e74c3c', line=dict(color='black', width=1)),
#     hoverinfo='text',
#     hovertext=door_text,
#     name='Doors',
#     legendgroup='Doors',
#     showlegend=True,
# )

# cam_trace = go.Scatter(
#     x=cam_x, y=cam_y,
#     mode='markers+text',
#     text=[c.replace('<b>Camera ID:</b> ', '') for c in cam_text],
#     textposition='bottom center',
#     textfont=dict(size=7, color='#1b4f72'),
#     marker=dict(size=9, color='#2980b9', symbol='triangle-up',
#                 line=dict(color='black', width=1)),
#     hoverinfo='text',
#     hovertext=cam_text,
#     name='Cameras',
#     legendgroup='Cameras',
#     showlegend=True,
# )

# # ------------------------------------------------------------------
# # 5. Per-edge traces
# #    - Faint AND hot states are both dashed; hot is thicker/darker.
# #    - Vertex-dense invisible hit line (21 points) so hover wins mid-segment.
# #    - All edges share legendgroup='Mesh'; only the first shows in legend.
# #    - Hit trace carries a dark navy hover label (matches the hot line color).
# # ------------------------------------------------------------------
# FAINT_COLOR   = '#5d8aa8'
# FAINT_WIDTH   = 1.5
# FAINT_DASH    = 'dash'
# FAINT_OPACITY = 0.85

# HOT_COLOR   = '#1a5276'
# HOT_WIDTH   = 4
# HOT_DASH    = 'dash'    # stays dashed, just bolder than faint
# HOT_OPACITY = 1.0

# HIT_WIDTH    = 18      # invisible hit line thickness (px)
# HIT_SEGMENTS = 20      # sub-segments per edge for dense hover coverage

# def edge_hover_text(i, j):
#     # Each camera on its own line; no coordinates.
#     # A <br> between label and value keeps the box from getting very wide
#     # when the name/id is long.
#     return (
#         f'<b>Connection</b><br>'
#         f'Cam 1: {camera_ids[i]}<br>'
#         f'Cam 2: {camera_ids[j]}'
#     )

# def build_edge_traces(hot_edge=None):
#     traces = []
#     for idx, (i, j) in enumerate(edges):
#         xi, yi = camera_coords[i]
#         xj, yj = camera_coords[j]
#         is_hot = (hot_edge is not None and (i, j) == hot_edge)
#         is_first = (idx == 0)

#         # --- visible line (dashed in both faint and hot states) ---
#         traces.append(go.Scatter(
#             x=[xi, xj, None],
#             y=[yi, yj, None],
#             mode='lines',
#             line=dict(
#                 color=HOT_COLOR if is_hot else FAINT_COLOR,
#                 width=HOT_WIDTH if is_hot else FAINT_WIDTH,
#                 dash=HOT_DASH if is_hot else FAINT_DASH,
#             ),
#             opacity=HOT_OPACITY if is_hot else FAINT_OPACITY,
#             hoverinfo='none',
#             showlegend=is_first,
#             legendgroup='Mesh',
#             name='Mesh',
#         ))

#         # --- vertex-dense invisible hit line ---
#         hx, hy = [], []
#         for t in range(HIT_SEGMENTS + 1):
#             f = t / HIT_SEGMENTS
#             hx.append(xi + (xj - xi) * f)
#             hy.append(yi + (yj - yi) * f)

#         traces.append(go.Scatter(
#             x=hx,
#             y=hy,
#             mode='lines',
#             line=dict(color='rgba(0,0,0,0)', width=HIT_WIDTH),
#             hoverinfo='text',
#             hovertext=edge_hover_text(i, j),
#             hoverlabel=dict(
#                 bgcolor='#1a5276',          # dark navy hover box
#                 bordercolor='#1a5276',
#                 font=dict(color='white', size=12),
#             ),
#             showlegend=False,
#             legendgroup='Mesh',
#             name=f'hit-{i}-{j}',
#         ))
#     return traces

# # ------------------------------------------------------------------
# # 6. Build the figure once
# # ------------------------------------------------------------------
# EDGE_COUNT = len(edges)
# DOOR_INDEX = 2 * EDGE_COUNT
# CAM_INDEX  = 2 * EDGE_COUNT + 1

# BASE_TRACES = build_edge_traces(hot_edge=None)

# FIG = go.Figure(data=BASE_TRACES + [door_trace, cam_trace])
# FIG.update_layout(
#     title=dict(
#         text='Interactive Factory Map — Hover a Connection to Highlight It',
#         font=dict(size=16),
#     ),
#     shapes=shapes,
#     annotations=annotations,
#     xaxis=dict(range=[-30, width_max + 30],
#                title='X Coordinate (meters)', showgrid=True),
#     yaxis=dict(range=[-30, height_max + 30],
#                title='Y Coordinate (meters)', showgrid=True,
#                scaleanchor='x', scaleratio=1),
#     template='plotly_white',
#     hovermode='closest',
#     margin=dict(l=60, r=30, t=60, b=50),
#     uirevision='factory-map',
#     legend=dict(
#         orientation='h',
#         yanchor='bottom', y=1.02,
#         xanchor='right',  x=1,
#     ),
# )

# # ------------------------------------------------------------------
# # 7. Dash app
# # ------------------------------------------------------------------
# app = Dash(__name__)

# app.layout = html.Div([
#     dcc.Graph(
#         id='factory-map',
#         figure=FIG,
#         style={'width': '1100px', 'height': '650px'},
#         config={'displayModeBar': True},
#         clear_on_unhover=True,
#     ),
# ])

# # ------------------------------------------------------------------
# # 8. Hover callback — restyle only the two affected edges.
# # ------------------------------------------------------------------
# _last_hot = {'idx': None}

# def _set_edge_style(fig, k, hot):
#     vis_idx = 2 * k
#     fig.data[vis_idx].line.color = HOT_COLOR   if hot else FAINT_COLOR
#     fig.data[vis_idx].line.width = HOT_WIDTH   if hot else FAINT_WIDTH
#     fig.data[vis_idx].line.dash  = HOT_DASH    if hot else FAINT_DASH
#     fig.data[vis_idx].opacity    = HOT_OPACITY if hot else FAINT_OPACITY

# @callback(
#     Output('factory-map', 'figure'),
#     Input('factory-map', 'hoverData'),
#     prevent_initial_call=True,
# )
# def highlight_edge(hover_data):
#     hot_k = None
#     if hover_data and hover_data.get('points'):
#         cn = hover_data['points'][0].get('curveNumber')
#         if cn is not None and 0 <= cn < 2 * EDGE_COUNT and cn % 2 == 1:
#             hot_k = cn // 2

#     if hot_k == _last_hot['idx']:
#         return no_update

#     if _last_hot['idx'] is not None:
#         _set_edge_style(FIG, _last_hot['idx'], hot=False)
#     if hot_k is not None:
#         _set_edge_style(FIG, hot_k, hot=True)
#     _last_hot['idx'] = hot_k

#     return FIG

# if __name__ == '__main__':
#     app.run(debug=True)






















# for diff k values cameras















import json5
import math
import plotly.graph_objects as go
from dash import Dash, dcc, html, Input, Output, callback, no_update

# ==================================================================
# CONFIGURATION
# ------------------------------------------------------------------
# How many neighbors each camera connects to.
#   0  or  'max'  or  None  -> connect to EVERY other camera (full mesh)
#   N  (>= 1)               -> connect to the N nearest cameras
# ==================================================================
NEIGHBORS_PER_CAMERA = 4

# ------------------------------------------------------------------
# 1. Load data
# ------------------------------------------------------------------
with open('factory_map.jsonc', 'r') as f:
    data = json5.load(f)

floor = data['factory_floor']
width_max = floor['dimensions']['width']
height_max = floor['dimensions']['height']

shapes = []
annotations = []

door_x, door_y, door_text = [], [], []
cam_x, cam_y, cam_text = [], [], []
camera_coords = []
camera_ids = []

# ------------------------------------------------------------------
# 2. Process rooms, doors, cameras
# ------------------------------------------------------------------
for room in floor['rooms']:
    coords = room['coordinates']
    x_min, y_min = coords['x_min'], coords['y_min']
    x_max, y_max = coords['x_max'], coords['y_max']

    shapes.append(dict(
        type='rect',
        x0=x_min, y0=y_min, x1=x_max, y1=y_max,
        line=dict(color='#2c3e50', width=2),
        fillcolor='#ecf0f1',
        opacity=0.7,
    ))

    annotations.append(dict(
        x=(x_min + x_max) / 2,
        y=(y_min + y_max) / 2,
        text=f"<b>{room['name']}</b>",
        showarrow=False,
        font=dict(size=10, color='#2c3e50'),
    ))

    for door in room['doors']:
        dx, dy = door['position']['x'], door['position']['y']
        door_x.append(dx)
        door_y.append(dy)
        door_text.append(
            f'<b>Door ID:</b> {door["door_id"]}<br>Type: {door["type"]}<br>Wall: {door["wall"]}'
        )

        for cam in door.get('cameras', []):
            cx = cam['position']['x']
            cy = cam['position']['y']
            camera_coords.append((cx, cy))
            camera_ids.append(cam['camera_id'])
            cam_x.append(cx)
            cam_y.append(cy)
            cam_text.append(f'<b>Camera ID:</b> {cam["camera_id"]}')

# ------------------------------------------------------------------
# 3. Build edges (closed loop + configurable N-NN)
# ------------------------------------------------------------------
edges = set()
n = len(camera_coords)

def _resolve_neighbor_count(value, num_cameras):
    """
    0 / 'max' / None  -> num_cameras - 1  (connect to all others)
    positive int N    -> min(N, num_cameras - 1)
    anything else     -> full mesh + warning
    """
    max_others = max(num_cameras - 1, 0)

    if value is None:
        return max_others
    if isinstance(value, str) and value.strip().lower() in ('max', 'all', '0'):
        return max_others
    if isinstance(value, (int, float)) and value == 0:
        return max_others
    if isinstance(value, int) and value > 0:
        return min(value, max_others)

    print(f"[warn] NEIGHBORS_PER_CAMERA={value!r} is invalid; "
          f"falling back to full mesh ({max_others}).")
    return max_others

N_NEIGHBORS = _resolve_neighbor_count(NEIGHBORS_PER_CAMERA, n)
print(f"[info] Each camera will connect to {N_NEIGHBORS} nearest neighbor(s).")

if n > 0:
    cx_mean = sum(c[0] for c in camera_coords) / n
    cy_mean = sum(c[1] for c in camera_coords) / n

    def angle_from_centroid(cam):
        return math.atan2(cam[1] - cy_mean, cam[0] - cx_mean)

    sorted_indices = sorted(range(n),
                            key=lambda i: angle_from_centroid(camera_coords[i]))

    # Closed loop around the centroid perimeter
    for i in range(n):
        idx1 = sorted_indices[i]
        idx2 = sorted_indices[(i + 1) % n]
        edges.add(tuple(sorted((idx1, idx2))))

    # Configurable N-nearest-neighbor connections
    for i, (x1, y1) in enumerate(camera_coords):
        distances = []
        for j, (x2, y2) in enumerate(camera_coords):
            if i != j:
                distances.append((math.hypot(x2 - x1, y2 - y1), j))
        distances.sort(key=lambda t: t[0])
        for _, j in distances[:N_NEIGHBORS]:
            edges.add(tuple(sorted((i, j))))

edges = sorted(edges)

# ------------------------------------------------------------------
# 4. Static traces — with legend groups so they can be toggled natively
# ------------------------------------------------------------------
door_trace = go.Scatter(
    x=door_x, y=door_y,
    mode='markers+text',
    text=[d.split('<br>')[0].replace('<b>Door ID:</b> ', '') for d in door_text],
    textposition='top center',
    textfont=dict(size=7, color='#c0392b'),
    marker=dict(size=9, color='#e74c3c', line=dict(color='black', width=1)),
    hoverinfo='text',
    hovertext=door_text,
    name='Doors',
    legendgroup='Doors',
    showlegend=True,
)

cam_trace = go.Scatter(
    x=cam_x, y=cam_y,
    mode='markers+text',
    text=[c.replace('<b>Camera ID:</b> ', '') for c in cam_text],
    textposition='bottom center',
    textfont=dict(size=7, color='#1b4f72'),
    marker=dict(size=9, color='#2980b9', symbol='triangle-up',
                line=dict(color='black', width=1)),
    hoverinfo='text',
    hovertext=cam_text,
    name='Cameras',
    legendgroup='Cameras',
    showlegend=True,
)

# ------------------------------------------------------------------
# 5. Per-edge traces
#    - Faint AND hot states are both dashed; hot is thicker/darker.
#    - Vertex-dense invisible hit line (21 points) so hover wins mid-segment.
#    - All edges share legendgroup='Mesh'; only the first shows in legend.
#    - Hit trace carries a dark navy hover label (matches the hot line color).
# ------------------------------------------------------------------
FAINT_COLOR   = '#5d8aa8'
FAINT_WIDTH   = 1.5
FAINT_DASH    = 'dash'
FAINT_OPACITY = 0.85

HOT_COLOR   = '#1a5276'
HOT_WIDTH   = 4
HOT_DASH    = 'dash'      # stays dashed, just bolder than faint
HOT_OPACITY = 1.0

HIT_WIDTH    = 18      # invisible hit line thickness (px)
HIT_SEGMENTS = 20      # sub-segments per edge for dense hover coverage

def edge_hover_text(i, j):
    return (
        f'<b>Connection</b><br>'
        f'Cam 1: {camera_ids[i]}<br>'
        f'Cam 2: {camera_ids[j]}'
    )

def build_edge_traces(hot_edge=None):
    traces = []
    for idx, (i, j) in enumerate(edges):
        xi, yi = camera_coords[i]
        xj, yj = camera_coords[j]
        is_hot = (hot_edge is not None and (i, j) == hot_edge)
        is_first = (idx == 0)

        # --- visible line (dashed in both faint and hot states) ---
        traces.append(go.Scatter(
            x=[xi, xj, None],
            y=[yi, yj, None],
            mode='lines',
            line=dict(
                color=HOT_COLOR if is_hot else FAINT_COLOR,
                width=HOT_WIDTH if is_hot else FAINT_WIDTH,
                dash=HOT_DASH if is_hot else FAINT_DASH,
            ),
            opacity=HOT_OPACITY if is_hot else FAINT_OPACITY,
            hoverinfo='none',
            showlegend=is_first,
            legendgroup='Mesh',
            name='Mesh',
        ))

        # --- vertex-dense invisible hit line ---
        hx, hy = [], []
        for t in range(HIT_SEGMENTS + 1):
            f = t / HIT_SEGMENTS
            hx.append(xi + (xj - xi) * f)
            hy.append(yi + (yj - yi) * f)

        traces.append(go.Scatter(
            x=hx,
            y=hy,
            mode='lines',
            line=dict(color='rgba(0,0,0,0)', width=HIT_WIDTH),
            hoverinfo='text',
            hovertext=edge_hover_text(i, j),
            hoverlabel=dict(
                bgcolor='#1a5276',
                bordercolor='#1a5276',
                font=dict(color='white', size=12),
            ),
            showlegend=False,
            legendgroup='Mesh',
            name=f'hit-{i}-{j}',
        ))
    return traces

# ------------------------------------------------------------------
# 6. Build the figure once
# ------------------------------------------------------------------
EDGE_COUNT = len(edges)
DOOR_INDEX = 2 * EDGE_COUNT
CAM_INDEX  = 2 * EDGE_COUNT + 1

BASE_TRACES = build_edge_traces(hot_edge=None)

FIG = go.Figure(data=BASE_TRACES + [door_trace, cam_trace])
FIG.update_layout(
    title=dict(
        text='Interactive Factory Map — Hover a Connection to Highlight It',
        font=dict(size=16),
    ),
    shapes=shapes,
    annotations=annotations,
    xaxis=dict(range=[-30, width_max + 30],
               title='X Coordinate (meters)', showgrid=True),
    yaxis=dict(range=[-30, height_max + 30],
               title='Y Coordinate (meters)', showgrid=True,
               scaleanchor='x', scaleratio=1),
    template='plotly_white',
    hovermode='closest',
    margin=dict(l=60, r=30, t=60, b=50),
    uirevision='factory-map',
    legend=dict(
        orientation='h',
        yanchor='bottom', y=1.02,
        xanchor='right',  x=1,
    ),
)

# ------------------------------------------------------------------
# 7. Dash app
# ------------------------------------------------------------------
app = Dash(__name__)

app.layout = html.Div([
    dcc.Graph(
        id='factory-map',
        figure=FIG,
        style={'width': '1100px', 'height': '650px'},
        config={'displayModeBar': True},
        clear_on_unhover=True,
    ),
])

# ------------------------------------------------------------------
# 8. Hover callback — restyle only the two affected edges.
# ------------------------------------------------------------------
_last_hot = {'idx': None}

def _set_edge_style(fig, k, hot):
    vis_idx = 2 * k
    fig.data[vis_idx].line.color = HOT_COLOR   if hot else FAINT_COLOR
    fig.data[vis_idx].line.width = HOT_WIDTH   if hot else FAINT_WIDTH
    fig.data[vis_idx].line.dash  = HOT_DASH    if hot else FAINT_DASH
    fig.data[vis_idx].opacity    = HOT_OPACITY if hot else FAINT_OPACITY

@callback(
    Output('factory-map', 'figure'),
    Input('factory-map', 'hoverData'),
    prevent_initial_call=True,
)
def highlight_edge(hover_data):
    hot_k = None
    if hover_data and hover_data.get('points'):
        cn = hover_data['points'][0].get('curveNumber')
        if cn is not None and 0 <= cn < 2 * EDGE_COUNT and cn % 2 == 1:
            hot_k = cn // 2

    if hot_k == _last_hot['idx']:
        return no_update

    if _last_hot['idx'] is not None:
        _set_edge_style(FIG, _last_hot['idx'], hot=False)
    if hot_k is not None:
        _set_edge_style(FIG, hot_k, hot=True)
    _last_hot['idx'] = hot_k

    return FIG

if __name__ == '__main__':
    app.run(debug=True)