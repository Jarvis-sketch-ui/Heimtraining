import numpy as np,json,glob,os,collections,sys
M=np.load('txt.npy');V=json.load(open('txt.json'));N=[v[0] for v in V];F=sorted(glob.glob('img/*.jpg'));L=[os.path.basename(f).split('__')[0] for f in F]
MAP={'apple_pie':'Apfelkuchen','baby_back_ribs':'Spareribs','bruschetta':'Bruschetta','caesar_salad':'Caesar Salad','caprese_salad':'Tomate Mozzarella','cheesecake':'Käsekuchen','chicken_curry':'Hähnchen-Curry mit Reis|Thai-Curry','chicken_wings':'Chicken Wings','chocolate_cake':'Schokokuchen','chocolate_mousse':'Pudding Schoko|Schokokuchen','churros':'Churros','club_sandwich':'Sandwich','cup_cakes':'Cupcake','donuts':'Donut','dumplings':'Gefüllte Teigtaschen','eggs_benedict':'Eier Benedict','falafel':'Falafel','filet_mignon':'Rindersteak','fish_and_chips':'Fisch mit Pommes','french_fries':'Pommes frites','french_toast':'French Toast','fried_rice':'Gebratener Reis','frozen_yogurt':'Fruchtjoghurt|Eisbecher','garlic_bread':'Knoblauchbrot','gnocchi':'Gnocchi','greek_salad':'Griechischer Salat','grilled_salmon':'Lachsfilet gebraten','gyoza':'Gefüllte Teigtaschen','hamburger':'Hamburger|Cheeseburger','hot_dog':'Hotdog','hummus':'Hummus','ice_cream':'Eis (Vanille)|Eisbecher','lasagna':'Lasagne','macaroni_and_cheese':'Mac and Cheese','macarons':'Macaron','nachos':'Nachos mit Käse','omelette':'Omelett','onion_rings':'Zwiebelringe','pad_thai':'Pad Thai','paella':'Paella','pancakes':'Pfannkuchen|Pancakes mit Sirup','pho':'Asia-Nudelsuppe','pizza':'Pizza Margherita|Salamipizza|Flammkuchen','pork_chop':'Schweinefilet','pulled_pork_sandwich':'Pulled Pork','ramen':'Ramen','ravioli':'Ravioli','risotto':'Risotto','sashimi':'Sushi','spaghetti_bolognese':'Spaghetti Bolognese','spaghetti_carbonara':'Spaghetti Carbonara','spring_rolls':'Frühlingsrolle','steak':'Rindersteak','strawberry_shortcake':'Erdbeerkuchen','sushi':'Sushi','tacos':'Taco','tiramisu':'Tiramisu','waffles':'Waffel'}
for m in ['vision_model_q4','vision_model_int8']:
    E=np.load(m+'.npy');S=E@M.T;n=t1=t3=t5=0;bad=collections.Counter();mx=[];rest=0
    for i,l in enumerate(L):
        o=[];
        for j in np.argsort(-S[i]):
            if N[j] not in o:o.append(N[j])
            if len(o)>=6:break
        if o[0]=='-':rest+=1
        if l not in MAP: continue
        w=MAP[l].split('|');n+=1;t1+=o[0] in w;t3+=any(x in w for x in o[:3]);t5+=any(x in w for x in o[:5]);mx.append(S[i].max())
        if o[0] not in w:bad[l+'->'+o[0]]+=1
    print(m,n,'top1 %.0f%% top3 %.0f%% top5 %.0f%%'%(100*t1/n,100*t3/n,100*t5/n),'als kein Essen',rest,'sim',np.percentile(mx,[1,10,50,90]).round(3)); print(bad.most_common(14))
