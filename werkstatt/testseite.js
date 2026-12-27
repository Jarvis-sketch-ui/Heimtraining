// Nur in test/index.html (setzt bauen.py ein), nur auf der veröffentlichten Seite: Alles, was die Testseite speichert, bekommt einen eigenen Anfang im Namen.
// So startet sie wie bei jemand Neuem, und die Daten und die Anmeldung der echten Website bleiben unberührt.
(function(){if(!/\.github\.io$/.test(location.hostname))return;try{
var L=window.localStorage,V='mantaro-test:',alle=function(){return Object.keys(L).filter(function(k){return k.indexOf(V)===0}).map(function(k){return k.slice(V.length)})};
var F={getItem:function(k){return L.getItem(V+k)},setItem:function(k,v){L.setItem(V+k,v)},removeItem:function(k){L.removeItem(V+k)},key:function(i){var a=alle();return i<a.length?a[i]:null},clear:function(){alle().forEach(function(k){L.removeItem(V+k)})}};
var P=new Proxy({},{get:function(t,k){if(typeof k!=='string')return undefined;if(k==='length')return alle().length;if(F[k])return F[k];var v=L.getItem(V+k);return v===null?undefined:v},
set:function(t,k,v){L.setItem(V+k,v);return true},has:function(t,k){return k in F||L.getItem(V+String(k))!==null},deleteProperty:function(t,k){L.removeItem(V+k);return true},ownKeys:alle,
getOwnPropertyDescriptor:function(t,k){var v=L.getItem(V+String(k));return v===null?undefined:{value:v,writable:true,enumerable:true,configurable:true}}});
Object.defineProperty(window,'localStorage',{configurable:true,value:P});if(window.localStorage===P)window.HT_NEBEN='mantaro-test';
}catch(e){}})();
