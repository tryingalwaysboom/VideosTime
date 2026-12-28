import br,json
b,g=br.start('main.js');e=g.evaluate('window.err');print(e or '');c=g.evaluate('M.cuts')+[42];b.close();json.dump(c,open('cuts.json','w'));print(len(c)-1,[round(x,2) for x in c])
