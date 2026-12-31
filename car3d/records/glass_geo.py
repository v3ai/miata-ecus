import sys,os; D=__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__))); sys.path.insert(0,D)
src=open(D+'/systems/glass.py').read().split('# ==== build ====')[0]; __file__=D+'/systems/glass.py'; exec(src)
