import json,numpy as np,glob,os
from PIL import Image
ID={int(k):v.strip() for k,v in json.load(open('fs/id2label.json')).items()}
PASTA='Nudeln gekocht|Nudeln mit Tomatensoße|Spaghetti Bolognese|Spaghetti Carbonara|Mac and Cheese|Lasagne|Nudelauflauf|Ravioli|Gnocchi|Käsespätzle|Spätzle|Nudelsalat|Pad Thai|Gebratene Nudeln|Ramen|Asia-Nudelsuppe'
SALAT='Gemischter Salat|Caesar Salad|Griechischer Salat|Blattsalat|Bowl mit Reis und Gemüse|Tomate Mozzarella'
BROT='Toastbrot|Vollkornbrot|Mischbrot|Brötchen|Käsebrot|Schinkenbrot|Belegtes Brötchen Käse|Sandwich|Knoblauchbrot|Bruschetta|Hamburger|Cheeseburger|Chicken Burger|Knäckebrot|Pulled Pork|Baguette|French Toast|Laugenbrezel|Croissant|Wrap Tortilla|Burrito'
KUCHEN='Kuchen (Rührkuchen)|Schokokuchen|Käsekuchen|Apfelkuchen|Erdbeerkuchen|Tiramisu|Cupcake|Muffin|Donut|Berliner|Zimtschnecke|Christstollen|Waffel|Pfannkuchen|Pancakes mit Sirup|Lebkuchen'
SUPPE='Linseneintopf|Chili con Carne|Kartoffelsuppe|Tomatensuppe|Gemüsesuppe|Hühnersuppe|Ramen|Asia-Nudelsuppe|Gulasch|Thai-Curry'
FLEISCH='Rindersteak|Schweinefilet|Schweinebraten|Spareribs|Gulasch|Schnitzel paniert|Frikadelle|Pulled Pork|Bacon|Gyros'
HUHN='Hähnchenbrust gebraten|Hähnchenschenkel|Chicken Wings|Chicken Nuggets|Hähnchen-Curry mit Reis|Schnitzel paniert|Chicken Burger|Hähnchen-Döner-Teller|Gyros'
WURST='Bratwurst|Wiener Würstchen|Weißwurst|Currywurst mit Soße|Hotdog|Salami|Schinkenbrot'
FISCH='Lachsfilet gebraten|Fisch paniert|Fischstäbchen|Fisch mit Pommes|Sushi|Lachs'
KART='Kartoffeln gekocht|Kartoffelbrei|Pommes frites|Bratkartoffeln|Kroketten|Kartoffelpuffer|Kartoffelgratin|Kartoffelsalat|Ofengemüse|Fisch mit Pommes'
REIS='Reis gekocht|Gebratener Reis|Risotto|Paella|Hähnchen-Curry mit Reis|Bowl mit Reis und Gemüse|Sushi|Milchreis|Couscous gekocht|Quinoa gekocht'
G={1:'Gummibärchen',3:'Pommes frites|Fisch mit Pommes|Bratkartoffeln|Hähnchen-Döner-Teller',4:'Schokolade Vollmilch|Schokoriegel|Pudding Schoko|Schokokuchen',5:'Kekse|Plätzchen|Lebkuchen|Macaron|Knäckebrot',6:'Popcorn süß',7:'Pudding Schoko|Milchreis',8:'Eis (Vanille)|Eisbecher|Eis am Stiel|Fruchtjoghurt',9:'Käse|Gouda|Feta|Mozzarella|Käsebrot|Tomate Mozzarella',10:KUCHEN,12:'Smoothie|Protein-Shake mit Milch|Milch 1,5 %|Eisbecher',13:'Kaffee schwarz|Cappuccino|Latte Macchiato|Kakao (Milch)',14:'Orangensaft|Apfelschorle|Smoothie|Limonade|Eistee',15:'Milch 1,5 %|Cappuccino|Latte Macchiato|Müsli|Cornflakes',16:'Tee ungesüßt|Eistee',17:'Mandeln|Studentenfutter|Müsli',19:'Cashews|Studentenfutter',22:'Walnüsse|Studentenfutter',23:'Erdnüsse geröstet|Studentenfutter',24:'Ei gekocht|Rührei|Spiegelei|Omelett|Eier Benedict|Rührei mit Speck|Ramen',25:'Apfel|Obstsalat|Apfelkuchen',28:'Avocado|Bowl mit Reis und Gemüse',29:'Banane|Obstsalat',30:'Erdbeeren|Obstsalat|Erdbeerkuchen|Fruchtjoghurt',31:'Kirschen',32:'Heidelbeeren|Obstsalat|Fruchtjoghurt',33:'Himbeeren|Obstsalat|Fruchtjoghurt',34:'Mango|Obstsalat',35:'Oliven',36:'Pfirsich|Obstsalat',38:'Birne|Obstsalat',40:'Ananas|Obstsalat',41:'Weintrauben|Obstsalat',42:'Kiwi|Obstsalat',43:'Honigmelone|Wassermelone|Obstsalat',44:'Orange|Mandarine|Obstsalat',45:'Wassermelone|Obstsalat',46:FLEISCH,47:FLEISCH,48:HUHN,49:WURST,50:FLEISCH+'|'+HUHN+'|Fisch paniert',51:FLEISCH,54:FISCH,56:'Garnelen|Paella|Pad Thai|Sushi',57:SUPPE,58:BROT,59:'Mais (Dose)|Gemüsepfanne',60:'Hamburger|Cheeseburger|Chicken Burger|Sandwich|Frikadelle',61:'Pizza Margherita|Salamipizza|Flammkuchen|Lahmacun',62:'Gefüllte Teigtaschen',63:'Gefüllte Teigtaschen|Ravioli|Maultaschen',64:PASTA,65:PASTA,66:REIS,67:'Quiche|Apfelkuchen|Lasagne|'+KUCHEN,68:'Tofu',69:'Aubergine|Ofengemüse|Gemüsepfanne',70:KART,72:'Blumenkohl|Gemüsepfanne|Ofengemüse',73:'Tomate|Tomate Mozzarella|Bruschetta|'+SALAT,80:SALAT+'|Spinat',81:'Kürbis|Süßkartoffel|Ofengemüse',82:'Gurke|'+SALAT,84:'Karotte|Ofengemüse|Gemüsepfanne|Gemüsesuppe',85:'Spargel|Grüne Bohnen|Gemüsepfanne',87:'Brokkoli|Gemüsepfanne|Ofengemüse',90:'Erbsen (TK)|Grüne Bohnen|Gemüsepfanne',91:'Rotkohl|Blattsalat|'+SALAT,93:'Zwiebel|Zwiebelringe|Gemüsepfanne|Ofengemüse',94:'Paprika rot|Gemüsepfanne|Ofengemüse',95:'Grüne Bohnen|Spargel|Gemüsepfanne',96:'Grüne Bohnen|Spargel|Gemüsepfanne',97:'Champignons|Gemüsepfanne',98:'Champignons|Gemüsepfanne',99:'Champignons',100:'Champignons|Gemüsepfanne',101:'Champignons|Gemüsepfanne',102:SALAT}
G={k:set(v.split('|')) for k,v in G.items()}
GN={80:'Salat grün|Krautsalat',102:'Salat grün|Krautsalat',91:'Sauerkraut|Krautsalat|Rosenkohl|Salat grün',46:'Rinderroulade|Geschnetzeltes|Leberkäse',47:'Rinderroulade|Geschnetzeltes|Leberkäse|Schinken gekocht',51:'Rinderroulade|Geschnetzeltes',50:'Geschnetzeltes|Leberkäse',48:'Geschnetzeltes|Hähnchenbrust gebraten',49:'Leberkäse',64:'Tortellini',65:'Tortellini',63:'Tortellini|Semmelknödel|Kartoffelknödel',62:'Semmelknödel|Kartoffelknödel|Brötchen',81:'Kürbis gekocht',82:'Zucchini',32:'Brombeeren',33:'Brombeeren',44:'Grapefruit|Pfirsich',36:'Mandarine|Orange',70:'Kartoffelknödel',24:'Mozzarella',9:'Tofu',90:'Salat grün',58:'Semmelknödel'}
for k,v in GN.items(): G[k]|=set(v.split('|'))
GP={52:'Bratensoße|Tomatensoße|Ketchup|Mayonnaise|Tzatziki|Geschnetzeltes|Rinderroulade|Gulasch|Hummus|Thai-Curry',18:'Kidneybohnen (Dose)|Chili con Carne',20:'Granatapfel|Kirschen|Himbeeren',37:'Orange|Grapefruit|Mandarine',71:'Knoblauch|Zwiebel',27:'Pfirsich|Orange',55:'Garnelen|Paella',53:'Garnelen',76:'Zwiebel|Grüne Bohnen',83:'Radieschen|Zwiebel',88:'Grüne Bohnen|Gurke',89:'Salat grün|Spinat',92:'Sauerkraut',26:'Pflaumen',77:'Spinat|Brokkoli',74:'Spinat',75:'Spinat',2:'Quiche',79:'Grüne Bohnen'}
GP={k:set(v.split('|')) for k,v in GP.items()}
def lade(n=None):
    K=json.load(open('fs/klassen.json')); O=[]
    for i,_ in K[:n]:
        f=f'fs/{i:05d}'
        if not os.path.exists(f+'.png'): continue
        L=np.asarray(Image.open(f+'.png')); L=L if L.ndim==2 else L[...,0]; h=np.bincount(L.ravel(),minlength=104)/L.size; food=1-h[0]
        if food<.05: continue
        alle={c:h[c] for c in range(1,104) if h[c]>.002}; gross=[c for c,a in alle.items() if a>=.04 and a/food>=.07 and c in G]
        O.append((i,f+'.jpg',gross,alle,L))
    return O
def werte(pred,D,mehr=False):
    n=tp=pp=ok=voll=nb=0; fehl=[]
    for P,(i,f,gross,alle,L) in zip(pred,D):
        if mehr and len(gross)<2: continue
        if not gross: continue
        nb+=1; tr=[bool(G[c]&set(P)) for c in gross]; n+=len(tr); tp+=sum(tr); voll+=all(tr)
        W=set().union(*[G.get(c,set())|GP.get(c,set()) for c in alle]) if alle else set(); q=[p in W for p in P]; pp+=len(q); ok+=sum(q); fehl.append((i,[p for p,x in zip(P,q) if not x],[ID[c] for c,x in zip(gross,tr) if not x],P))
    return dict(bilder=nb,gefunden=round(100*tp/max(n,1),1),richtig=round(100*ok/max(pp,1),1),alles=round(100*voll/max(nb,1),1),je_bild=round(pp/max(nb,1),2)),fehl
