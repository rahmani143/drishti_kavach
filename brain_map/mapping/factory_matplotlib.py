# import json
# import matplotlib.pyplot as plt
# import matplotlib.patches as patches

# # 1. Load the JSON factory map
# with open('mapping\\factory_map.json', 'r') as f:
#     data = json.load(f)

# floor = data['factory_floor']
# width_max = floor['dimensions']['width']
# height_max = floor['dimensions']['height']

# # 2. Set up the plot canvas
# fig, ax = plt.subplots(figsize=(14, 7))

# # 3. Draw rooms and doors
# for room in floor['rooms']:
#     coords = room['coordinates']
#     x = coords['x_min']
#     y = coords['y_min']
#     w = coords['x_max'] - coords['x_min']
#     h = coords['y_max'] - coords['y_min']
    
#     # Draw room rectangle
#     rect = patches.Rectangle(
#         (x, y), w, h, 
#         linewidth=1.5, 
#         edgecolor='#2c3e50', 
#         facecolor='#ecf0f1', 
#         alpha=0.8
#     )
#     ax.add_patch(rect)
    
#     # Add room name label in the center
#     ax.text(
#         x + w / 2, y + h / 2, 
#         room['name'], 
#         horizontalalignment='center', 
#         verticalalignment='center', 
#         fontsize=9, 
#         weight='bold',
#         color='#2c3e50',
#         wrap=True
#     )
    
#     # Draw doors
#     for door in room['doors']:
#         dx = door['position']['x']
#         dy = door['position']['y']
#         ax.plot(dx, dy, marker='o', markersize=8, color='#e74c3c', markeredgecolor='black')
#         ax.text(
#             dx, dy + 6, 
#             door['door_id'], 
#             fontsize=7, 
#             color='#c0392b', 
#             weight='semibold',
#             horizontalalignment='center'
#         )

# # 4. Configure layout and boundaries
# ax.set_xlim(0, width_max)
# ax.set_ylim(0, height_max)
# ax.set_aspect('equal')
# ax.set_xlabel('X Coordinate (meters)', fontsize=10)
# ax.set_ylabel('Y Coordinate (meters)', fontsize=10)
# ax.set_title('Factory Floor Map (Matplotlib)', fontsize=14, weight='bold', pad=15)
# plt.grid(True, linestyle='--', alpha=0.5)

# # Show the plot
# plt.tight_layout()
# plt.show()









# import json5
# import matplotlib.pyplot as plt
# import matplotlib.patches as patches

# # 1. Load JSON
# with open('factory_map.jsonc', 'r') as f:
#     data = json5.load(f)

# floor = data['factory_floor']
# width_max = floor['dimensions']['width']
# height_max = floor['dimensions']['height']

# # 2. Setup Plot
# fig, ax = plt.subplots(figsize=(14, 7))

# # 3. Draw Rooms & Doors & Cameras
# for room in floor['rooms']:
#     coords = room['coordinates']
#     x, y = coords['x_min'], coords['y_min']
#     w = coords['x_max'] - coords['x_min']
#     h = coords['y_max'] - coords['y_min']
    
#     # Room Box
#     rect = patches.Rectangle((x, y), w, h, linewidth=1.5, edgecolor='#2c3e50', facecolor='#ecf0f1', alpha=0.8)
#     ax.add_patch(rect)
    
#     # Room Label
#     ax.text(x + w / 2, y + h / 2, room['name'], horizontalalignment='center', verticalalignment='center', fontsize=9, weight='bold', color='#2c3e50')
    
#     # Doors and Cameras
#     for door in room['doors']:
#         dx, dy = door['position']['x'], door['position']['y']
#         ax.plot(dx, dy, marker='o', markersize=8, color='#e74c3c', markeredgecolor='black')
#         ax.text(dx, dy + 6, door['door_id'], fontsize=6, color='#c0392b', horizontalalignment='center')
        
#         # Plot Cameras near door
#         for cam in door.get('cameras', []):
#             cx, cy = cam['position']['x'], cam['position']['y']
#             ax.plot(cx, cy, marker='^', markersize=6, color='#2980b9', markeredgecolor='black')
#             ax.text(cx, cy + 4, cam['camera_id'], fontsize=5, color='#2980b9', horizontalalignment='center')

# # 4. Configure bounds
# ax.set_xlim(-15, width_max + 15)
# ax.set_ylim(-15, height_max + 15)
# ax.set_aspect('equal')
# ax.set_xlabel('X Coordinate (meters)')
# ax.set_ylabel('Y Coordinate (meters)')
# ax.set_title('Factory Floor Map with Cameras (Matplotlib)', fontsize=14, weight='bold', pad=15)
# plt.grid(True, linestyle='--', alpha=0.5)

# plt.tight_layout()
# plt.show()







# all connected mesh network of cameras



# import json5
# import matplotlib.pyplot as plt
# import matplotlib.patches as patches

# # 1. Load the JSONC factory map using json5
# with open('factory_map.jsonc', 'r') as f:
#     data = json5.load(f)

# floor = data['factory_floor']
# width_max = floor['dimensions']['width']
# height_max = floor['dimensions']['height']

# # 2. Setup Plot
# fig, ax = plt.subplots(figsize=(14, 7))

# camera_coords = []

# # 3. Draw Rooms, Doors, and collect Camera Coordinates
# for room in floor['rooms']:
#     coords = room['coordinates']
#     x, y = coords['x_min'], coords['y_min']
#     w = coords['x_max'] - coords['x_min']
#     h = coords['y_max'] - coords['y_min']
    
#     # Room Box
#     rect = patches.Rectangle((x, y), w, h, linewidth=1.5, edgecolor='#2c3e50', facecolor='#ecf0f1', alpha=0.8)
#     ax.add_patch(rect)
    
#     # Room Label
#     ax.text(x + w / 2, y + h / 2, room['name'], horizontalalignment='center', verticalalignment='center', fontsize=9, weight='bold', color='#2c3e50')
    
#     # Doors and Cameras
#     for door in room['doors']:
#         dx, dy = door['position']['x'], door['position']['y']
#         ax.plot(dx, dy, marker='o', markersize=8, color='#e74c3c', markeredgecolor='black')
#         ax.text(dx, dy + 6, door['door_id'], fontsize=6, color='#c0392b', horizontalalignment='center')
        
#         # Cameras near door
#         for cam in door.get('cameras', []):
#             cx, cy = cam['position']['x'], cam['position']['y']
#             camera_coords.append((cx, cy))
#             ax.plot(cx, cy, marker='^', markersize=7, color='#2980b9', markeredgecolor='black', zorder=3)
#             ax.text(cx, cy + 5, cam['camera_id'], fontsize=5, color='#1b4f72', weight='semibold', horizontalalignment='center', zorder=4)

# # 4. Draw Mesh Connections between all cameras
# for i in range(len(camera_coords)):
#     for j in range(i + 1, len(camera_coords)):
#         x1, y1 = camera_coords[i]
#         x2, y2 = camera_coords[j]
#         ax.plot([x1, x2], [y1, y2], color='#3498db', linestyle='--', alpha=0.25, linewidth=0.8, zorder=2)

# # 5. Configure bounds and labels
# ax.set_xlim(-20, width_max + 20)
# ax.set_ylim(-20, height_max + 20)
# ax.set_aspect('equal')
# ax.set_xlabel('X Coordinate (meters)', fontsize=10)
# ax.set_ylabel('Y Coordinate (meters)', fontsize=10)
# ax.set_title('Factory Floor Map with Full Camera Mesh Network', fontsize=14, weight='bold', pad=15)
# plt.grid(True, linestyle='--', alpha=0.4)

# plt.tight_layout()
# plt.show()








# k = 3 connected unclosed loop 




# import json5
# import math
# import matplotlib.pyplot as plt
# import matplotlib.patches as patches

# # 1. Load the JSONC factory map using json5
# with open('factory_map.jsonc', 'r') as f:
#     data = json5.load(f)

# floor = data['factory_floor']
# width_max = floor['dimensions']['width']
# height_max = floor['dimensions']['height']

# # 2. Setup Plot
# fig, ax = plt.subplots(figsize=(14, 7))

# camera_coords = []

# # 3. Draw Rooms, Doors, and collect Camera Coordinates
# for room in floor['rooms']:
#     coords = room['coordinates']
#     x, y = coords['x_min'], coords['y_min']
#     w = coords['x_max'] - coords['x_min']
#     h = coords['y_max'] - coords['y_min']
    
#     # Room Box
#     rect = patches.Rectangle((x, y), w, h, linewidth=1.5, edgecolor='#2c3e50', facecolor='#ecf0f1', alpha=0.8)
#     ax.add_patch(rect)
    
#     # Room Label
#     ax.text(x + w / 2, y + h / 2, room['name'], horizontalalignment='center', verticalalignment='center', fontsize=9, weight='bold', color='#2c3e50')
    
#     # Doors and Cameras
#     for door in room['doors']:
#         dx, dy = door['position']['x'], door['position']['y']
#         ax.plot(dx, dy, marker='o', markersize=8, color='#e74c3c', markeredgecolor='black')
#         ax.text(dx, dy + 6, door['door_id'], fontsize=6, color='#c0392b', horizontalalignment='center')
        
#         # Cameras near door
#         for cam in door.get('cameras', []):
#             cx, cy = cam['position']['x'], cam['position']['y']
#             camera_coords.append((cx, cy))
#             ax.plot(cx, cy, marker='^', markersize=7, color='#2980b9', markeredgecolor='black', zorder=3)
#             ax.text(cx, cy + 5, cam['camera_id'], fontsize=5, color='#1b4f72', weight='semibold', horizontalalignment='center', zorder=4)

# # 4. Connect each camera to its 3 closest neighbors
# edges = set()
# for i, (x1, y1) in enumerate(camera_coords):
#     distances = []
#     for j, (x2, y2) in enumerate(camera_coords):
#         if i != j:
#             dist = math.hypot(x2 - x1, y2 - y1)
#             distances.append((dist, j))
#     # Sort by distance and pick the 3 closest
#     distances.sort(key=lambda item: item[0])
#     for _, j in distances[:3]:
#         edge = tuple(sorted((i, j)))
#         edges.add(edge)

# # Draw the nearest-neighbor mesh lines
# for i, j in edges:
#     x1, y1 = camera_coords[i]
#     x2, y2 = camera_coords[j]
#     ax.plot([x1, x2], [y1, y2], color='#3498db', linestyle='--', alpha=0.6, linewidth=1.2, zorder=2)

# # 5. Configure bounds and labels
# ax.set_xlim(-30, width_max + 30)
# ax.set_ylim(-30, height_max + 30)
# ax.set_aspect('equal')
# ax.set_xlabel('X Coordinate (meters)', fontsize=10)
# ax.set_ylabel('Y Coordinate (meters)', fontsize=10)
# ax.set_title('Factory Floor Map with 3-Nearest-Neighbor Camera Mesh', fontsize=14, weight='bold', pad=15)
# plt.grid(True, linestyle='--', alpha=0.4)

# plt.tight_layout()
# plt.show()









# closed loop with only one ring 





# import json5
# import math
# import matplotlib.pyplot as plt
# import matplotlib.patches as patches

# # 1. Load the JSONC factory map using json5
# with open('factory_map.jsonc', 'r') as f:
#     data = json5.load(f)

# floor = data['factory_floor']
# width_max = floor['dimensions']['width']
# height_max = floor['dimensions']['height']

# # 2. Setup Plot
# fig, ax = plt.subplots(figsize=(14, 7))

# camera_coords = []

# # 3. Draw Rooms, Doors, and collect Camera Coordinates
# for room in floor['rooms']:
#     coords = room['coordinates']
#     x, y = coords['x_min'], coords['y_min']
#     w = coords['x_max'] - coords['x_min']
#     h = coords['y_max'] - coords['y_min']
    
#     # Room Box
#     rect = patches.Rectangle((x, y), w, h, linewidth=1.5, edgecolor='#2c3e50', facecolor='#ecf0f1', alpha=0.8)
#     ax.add_patch(rect)
    
#     # Room Label
#     ax.text(x + w / 2, y + h / 2, room['name'], horizontalalignment='center', verticalalignment='center', fontsize=9, weight='bold', color='#2c3e50')
    
#     # Doors and Cameras
#     for door in room['doors']:
#         dx, dy = door['position']['x'], door['position']['y']
#         ax.plot(dx, dy, marker='o', markersize=8, color='#e74c3c', markeredgecolor='black')
#         ax.text(dx, dy + 6, door['door_id'], fontsize=6, color='#c0392b', horizontalalignment='center')
        
#         # Cameras near door
#         for cam in door.get('cameras', []):
#             cx, cy = cam['position']['x'], cam['position']['y']
#             camera_coords.append((cx, cy))
#             ax.plot(cx, cy, marker='^', markersize=7, color='#2980b9', markeredgecolor='black', zorder=3)
#             ax.text(cx, cy + 5, cam['camera_id'], fontsize=5, color='#1b4f72', weight='semibold', horizontalalignment='center', zorder=4)

# # 4. Create a single closed loop passing through all cameras (Nearest Neighbor TSP Tour)
# if camera_coords:
#     unvisited = set(range(len(camera_coords)))
#     current = 0
#     tour = [current]
#     unvisited.remove(current)

#     while unvisited:
#         next_node = min(
#             unvisited,
#             key=lambda j: math.hypot(camera_coords[j][0] - camera_coords[current][0], 
#                                      camera_coords[j][1] - camera_coords[current][1])
#         )
#         tour.append(next_node)
#         unvisited.remove(next_node)
#         current = next_node

#     # Draw the closed-loop sequence
#     for k in range(len(tour)):
#         u = tour[k]
#         v = tour[(k + 1) % len(tour)]  # Connects last node back to the first
#         x1, y1 = camera_coords[u]
#         x2, y2 = camera_coords[v]
#         ax.plot([x1, x2], [y1, y2], color='#e67e22', linestyle='-', alpha=0.8, linewidth=1.5, zorder=2)

# # 5. Configure bounds and labels
# ax.set_xlim(-30, width_max + 30)
# ax.set_ylim(-30, height_max + 30)
# ax.set_aspect('equal')
# ax.set_xlabel('X Coordinate (meters)', fontsize=10)
# ax.set_ylabel('Y Coordinate (meters)', fontsize=10)
# ax.set_title('Factory Floor Map with Closed-Loop Camera Tour', fontsize=14, weight='bold', pad=15)
# plt.grid(True, linestyle='--', alpha=0.4)

# plt.tight_layout()
# plt.show()












import json5
import math
import matplotlib.pyplot as plt
import matplotlib.patches as patches

# 1. Load the JSONC factory map using json5
with open('factory_map.jsonc', 'r') as f:
    data = json5.load(f)

floor = data['factory_floor']
width_max = floor['dimensions']['width']
height_max = floor['dimensions']['height']

# 2. Setup Plot
fig, ax = plt.subplots(figsize=(14, 7))

camera_coords = []

# 3. Draw Rooms, Doors, and collect Camera Coordinates
for room in floor['rooms']:
  coords = room['coordinates']
  x, y = coords['x_min'], coords['y_min']
  w = coords['x_max'] - coords['x_min']
  h = coords['y_max'] - coords['y_min']

  # Room Box
  rect = patches.Rectangle(
      (x, y),
      w,
      h,
      linewidth=1.5,
      edgecolor='#2c3e50',
      facecolor='#ecf0f1',
      alpha=0.8,
  )
  ax.add_patch(rect)

  # Room Label
  ax.text(
      x + w / 2,
      y + h / 2,
      room['name'],
      horizontalalignment='center',
      verticalalignment='center',
      fontsize=9,
      weight='bold',
      color='#2c3e50',
  )

  # Doors and Cameras
  for door in room['doors']:
    dx, dy = door['position']['x'], door['position']['y']
    ax.plot(
        dx, dy, marker='o', markersize=8, color='#e74c3c', markeredgecolor='black'
    )
    ax.text(
        dx,
        dy + 6,
        door['door_id'],
        fontsize=6,
        color='#c0392b',
        horizontalalignment='center',
    )

    # Cameras near door
    for cam in door.get('cameras', []):
      cx, cy = cam['position']['x'], cam['position']['y']
      camera_coords.append((cx, cy))
      ax.plot(
          cx,
          cy,
          marker='^',
          markersize=7,
          color='#2980b9',
          markeredgecolor='black',
          zorder=3,
      )
      ax.text(
          cx,
          cy + 5,
          cam['camera_id'],
          fontsize=5,
          color='#1b4f72',
          weight='semibold',
          horizontalalignment='center',
          zorder=4,
      )

# 4. Generate Closed Loop + 3-Nearest Neighbor Edges
edges = set()
n = len(camera_coords)

if n > 0:
  # Calculate centroid of all cameras
  cx_mean = sum(c[0] for c in camera_coords) / n
  cy_mean = sum(c[1] for c in camera_coords) / n


  # Sort cameras by polar angle around centroid to form a closed outer loop
  def angle_from_centroid(cam):
    return math.atan2(cam[1] - cy_mean, cam[0] - cx_mean)


  sorted_indices = sorted(range(n), key=lambda i: angle_from_centroid(camera_coords[i]))

  # Add closed loop ring edges
  for i in range(n):
    idx1 = sorted_indices[i]
    idx2 = sorted_indices[(i + 1) % n]
    edges.add(tuple(sorted((idx1, idx2))))

  # Add 3-nearest-neighbor edges
  for i, (x1, y1) in enumerate(camera_coords):
    distances = []
    for j, (x2, y2) in enumerate(camera_coords):
      if i != j:
        dist = math.hypot(x2 - x1, y2 - y1)
        distances.append((dist, j))
    distances.sort(key=lambda item: item[0])
    for _, j in distances[:3]:
      edges.add(tuple(sorted((i, j))))

# Draw the combined edges
for i, j in edges:
  x1, y1 = camera_coords[i]
  x2, y2 = camera_coords[j]
  ax.plot(
      [x1, x2],
      [y1, y2],
      color='#3498db',
      linestyle='--',
      alpha=0.6,
      linewidth=1.2,
      zorder=2,
  )

# 5. Configure bounds and labels
ax.set_xlim(-30, width_max + 30)
ax.set_ylim(-30, height_max + 30)
ax.set_aspect('equal')
ax.set_xlabel('X Coordinate (meters)', fontsize=10)
ax.set_ylabel('Y Coordinate (meters)', fontsize=10)
ax.set_title(
    'Factory Floor Map with Closed Loop & 3-NN Camera Network',
    fontsize=14,
    weight='bold',
    pad=15,
)
plt.grid(True, linestyle='--', alpha=0.4)

plt.tight_layout()
plt.show()