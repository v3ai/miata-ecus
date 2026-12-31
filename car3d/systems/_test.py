from lib import *
reset()
part('t_gear', gear((0, 0, 0), (0, 1, 0), 24, .03, .015, .01, 25, web=(.015, .022, .002))); part('t_spring', spring((.08, 0, -.03), (.08, 0, .04), .015, .003, 6)); part('t_hose', hose([(-.08, 0, 0), (-.1, 0, .05), (-.05, .03, .09), (0, .02, .1)], .012))
part('t_plate', plate(round_poly([(0, 0), (.1, 0), (.1, .05), (0, .05)], .01), .006, (-.05, .06, -.05), holes=[(.02, .025, .006), (.08, .025, .006)], material='cast_alu')); part('t_bolt', bolt((0, .05, .06), (0, -1, 0)))
same('t_bolt2', 't_bolt', Matrix.Translation((.03, 0, 0))); part('t_pipe', tube(fillet_path([(.12, 0, -.05), (.12, 0, .06), (.12, .08, .06)], .02), .008, 'exhaust', wall=.0015)); part('t_box', cut(box((.03, -.02, .09), (.04, .03, .02), 'black_plastic'), cyl((.03, -.05, .09), (.03, .02, .09), .006))); part('t_text', text('MAZDA', (.03, -.0355, .085), .008))
export('_test')
