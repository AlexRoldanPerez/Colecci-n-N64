// Conexión con Firebase: entrada con Google, sincronización y uso sin internet.
import {initializeApp} from "firebase/app";
import {getAuth,GoogleAuthProvider,signInWithPopup,signInWithCredential,onAuthStateChanged,signOut,connectAuthEmulator} from "firebase/auth";
import {initializeFirestore,persistentLocalCache,persistentMultipleTabManager,collection,doc,setDoc,deleteDoc,deleteField,onSnapshot,connectFirestoreEmulator,waitForPendingWrites} from "firebase/firestore";
const app=initializeApp({apiKey:"AIzaSyBFnF_TJ7PMRtfqEkJg5yXWKJKakc_PMeA",authDomain:"coleccion-n64.firebaseapp.com",projectId:"coleccion-n64",storageBucket:"coleccion-n64.firebasestorage.app",messagingSenderId:"1091579123087",appId:"1:1091579123087:web:ae2ff0271e0a8e029c67fa"});
const auth=getAuth(app);
const db=initializeFirestore(app,{localCache:persistentLocalCache({tabManager:persistentMultipleTabManager()})});
if(location.hostname==="localhost"){ // solo para pruebas en local
  connectAuthEmulator(auth,"http://localhost:9099",{disableWarnings:true});connectFirestoreEmulator(db,"localhost",8080);
  window.__entrar=(email)=>signInWithCredential(auth,GoogleAuthProvider.credential(JSON.stringify({sub:email,email,email_verified:true})));
}
const clone=v=>JSON.parse(JSON.stringify(v));
const abre=(id,v)=>id==="names"&&v&&v.c&&v.c.json?{c:JSON.parse(v.c.json)}:v;
const cierra=(id,v)=>id==="names"&&v&&v.c?{c:{json:JSON.stringify(v.c)}}:v;
const last={};let started=false;
const ready=new Promise(res=>{onAuthStateChanged(auth,u=>{pantalla(u);if(u)res(u)})});
function diff(a,b){const o={};let n=0;for(const k in b)if(JSON.stringify(a[k])!==JSON.stringify(b[k])){o[k]=b[k];n++}for(const k in a)if(!(k in b)){o[k]=undefined;n++}return n?o:null}
function aviso(t){const e=document.getElementById("login-msg");if(e)e.textContent=t}
function pantalla(u){
  const go=()=>{let e=document.getElementById("login");
    if(u){if(e)e.remove();return}
    if(e)return;e=document.createElement("div");e.id="login";
    e.innerHTML='<div class="lg"><img src="icono-192.png" alt="" width="96" height="96"><h1>Colección N64</h1><p>Entra con tu cuenta de Google para ver tu colección.</p><button id="login-b">Entrar con Google</button><p id="login-msg" role="status"></p></div>';
    document.body.appendChild(e);
    document.getElementById("login-b").onclick=()=>{aviso("Abriendo Google…");signInWithPopup(auth,new GoogleAuthProvider()).catch(x=>{
      aviso(x.code==="auth/popup-closed-by-user"||x.code==="auth/cancelled-popup-request"?"Has cerrado la ventana antes de entrar.":x.code==="auth/network-request-failed"?"No hay conexión. Inténtalo otra vez.":"No se ha podido entrar ("+x.code+").")})}};
  document.body?go():addEventListener("DOMContentLoaded",go)}
function sinPermiso(){const e=document.createElement("div");e.id="login";e.innerHTML='<div class="lg"><h1>Sin acceso</h1><p>Esta cuenta no tiene permiso para ver la colección, o faltan las reglas de Firebase.</p><button>Usar otra cuenta</button></div>';e.querySelector("button").onclick=()=>signOut(auth).then(()=>location.reload());document.body.appendChild(e)}
const api={
  collection:path=>({get:()=>new Promise((res,rej)=>{
    let snap=null,done=false;
    const fin=()=>{if(done||!snap)return;done=true;const docs=snap.docs.map(d=>({id:d.id,data:()=>abre(d.id,d.data())}));docs.forEach(d=>{const v=d.data();if(v&&v.c)last[d.id]=clone(cierra(d.id,v).c)});res({docs})};
    setTimeout(()=>{if(snap&&!snap.empty)fin()},navigator.onLine===false?300:5000);
    onSnapshot(collection(db,path),{includeMetadataChanges:true},s=>{
      if(!done){snap=s;if(!s.metadata.fromCache)fin();return}
      s.docChanges().forEach(c=>{const id=c.doc.id,v=c.doc.data();
        if(v&&v.c){if(c.type==="removed")return;const d=diff(last[id]||{},v.c);if(d){last[id]=clone(v.c);window.n64Remote&&window.n64Remote(id,id==="names"?abre(id,v).c:d)}}
        else if(v&&v.k)window.n64Remote&&window.n64Remote("foto",c.type==="removed"?{k:v.k}:v)})
    },e=>{if(e.code==="permission-denied")sinPermiso();rej(e)})})}),
  doc:path=>{const ref=doc(db,path),id=ref.id;return{
    set:v=>{v=cierra(id,clone(v));if(!v.c)return setDoc(ref,v);
      const ant=last[id];last[id]=clone(v.c);if(!ant)return setDoc(ref,v,{merge:true});
      const d=diff(ant,v.c);if(!d)return Promise.resolve();
      for(const k in d)if(d[k]===undefined)d[k]=deleteField();
      return setDoc(ref,{c:d},{merge:true})},
    delete:()=>deleteDoc(ref)}}};
const descargas={save:({filename,data})=>{
  const f=new File([data],filename,{type:"application/json"});
  if(/iPhone|iPad|iPod/.test(navigator.userAgent)&&navigator.canShare&&navigator.canShare({files:[f]}))return navigator.share({files:[f]});
  const a=document.createElement("a");a.href=URL.createObjectURL(f);a.download=filename;document.body.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(a.href),60000);return Promise.resolve()}};
window.claude={use:n=>n==="downloads"?Promise.resolve(descargas):n==="db"?ready.then(()=>api):n==="user"?ready.then(u=>({id:()=>Promise.resolve(u.uid)})):Promise.resolve(null)};
window.n64Salir=()=>signOut(auth).then(()=>location.reload());
window.n64Pendiente=()=>waitForPendingWrites(db);
if("serviceWorker" in navigator)addEventListener("load",()=>navigator.serviceWorker.register("sw.js").catch(()=>{}));
