"""Adds the 2023 grid and double substation to a copy of the robot-sketch tool. Run: python add_2023_field.py <copy of the skill folder>"""
import sys
p=sys.argv[1] + '/page/field.js'; t=open(p).read()
new=r"""
  grid_cone: { n: 'Grid, cone nodes', game: '2023', w: [-11, 11], deep: 56.25, up: 46, near: 'Grid', src: 'Posts 1.66 in, 34 in up at 22 3/4 in and 46 in up at 39 3/4 in from the front edge. 2023 manual, section 5. Structure simplified',
    art: by(() => [['fill', box(0, 0, 16, 1)], ['fill', box(16, 0, 56.25, 8)], ['pipe', [[22.75, 8], [22.75, 34]], 1.66], ['pipe', [[39.75, 8], [39.75, 46]], 1.66], ['text', [25, 29], 'Mid 34 in', 'start'], ['text', [42, 41], 'High 46 in', 'start'], ['text', [8, 3], 'Hybrid']], () => [['fill', box(-11, 0, 11, 8)], ['pipe', [[0, 8], [0, 46]], 1.66]], () => [['line', box(0, -11, 56.25, 11)], ['line', [[16, -11], [16, 11]]], ['ring', [[22.75, 0]], 1.66], ['ring', [[39.75, 0]], 1.66]]) },
  grid_cube: { n: 'Grid, cube nodes', game: '2023', w: [-9.125, 9.125], deep: 56.25, up: 35.5, near: 'Grid', src: 'Shelves 18 1/4 in wide, 17 in deep, 3 in walls. Wall tops 23 1/2 and 35 1/2 in up, 14 1/4 and 31 5/8 in from the front edge. 2023 manual, section 5',
    art: by(() => [['fill', box(0, 0, 14.25, 1)], ['fill', box(14.25, 0, 31.25, 20.5)], ['line', [[14.25, 20.5], [14.25, 23.5], [31.25, 23.5]]], ['fill', box(31.625, 0, 48.625, 32.5)], ['line', [[31.625, 32.5], [31.625, 35.5], [48.625, 35.5]]], ['text', [22.7, 13], 'Mid 23 1/2 in'], ['text', [40, 25], 'High 35 1/2 in']], () => [['fill', box(-9.125, 0, 9.125, 32.5)], ['line', [[-9.125, 32.5], [-9.125, 35.5]]], ['line', [[9.125, 32.5], [9.125, 35.5]]]], () => [['line', box(0, -9.125, 56.25, 9.125)], ['line', box(14.25, -9.125, 31.25, 9.125)], ['line', box(31.625, -9.125, 48.625, 9.125)]]) },
  double_sub: { n: 'Double substation', game: '2023', w: [-7, 7], deep: 14, up: 78, near: 'Substation', src: 'Shelf 37 3/8 in up, 14 in wide, 13 in deep. Stands 14 in into the field, 78 in tall. 2023 manual, section 5. Structure below the shelf and the window simplified',
    art: by(() => [['fill', box(0, 35.9, 13, 37.375)], ['fill', box(13, 0, 14, 78)], ['text', [6.5, 31], 'Shelf'], ['text', [6.5, 26], '37 3/8 in']], () => [['fill', box(-7, 35.9, 7, 37.375)]], () => [['line', box(0, -7, 13, 7)], ['fill', box(13, -7, 14, 7)]]) },"""
m="Object.assign(M.EL, {"
assert t.count(m)==1
t=t.replace(m,m+new); open(p,'w').write(t)
p=sys.argv[1] + '/page/library.js'; t=open(p).read()
m="'net', 'processor']"; assert t.count(m)==1
t=t.replace(m,"'net', 'processor', 'grid_cone', 'grid_cube', 'double_sub']"); open(p,'w').write(t)
