/* ContractShield: optional Google Analytics, disabled until visitor opt-in. */
(function () {
  "use strict";
  if (!/^(www\.)?contractshield\.ca$/.test(location.hostname) || !/^\/(?:index\.html)?$/.test(location.pathname)) return;
  var id="G-63R4HQZJER", key="cs_analytics_preference", started=false;
  function preference(){try{return localStorage.getItem(key);}catch(e){return null;}}
  function save(v){try{localStorage.setItem(key,v);}catch(e){}}
  function start(){
    if(started)return;
    started=true;
    window["ga-disable-"+id]=false;
    window.dataLayer=window.dataLayer||[];
    window.gtag=window.gtag||function(){window.dataLayer.push(arguments);};
    window.gtag("consent","default",{analytics_storage:"granted",ad_storage:"denied",ad_user_data:"denied",ad_personalization:"denied"});
    window.gtag("js",new Date());
    var ref="";
    try{if(document.referrer){var r=new URL(document.referrer);ref=r.origin+"/";}}catch(e){}
    window.gtag("config",id,{allow_google_signals:false,allow_ad_personalization_signals:false,cookie_domain:"none",cookie_flags:"SameSite=Lax;Secure",page_location:location.origin+location.pathname,page_referrer:ref});
    var script=document.createElement("script");script.async=true;script.src="https://www.googletagmanager.com/gtag/js?id="+id;document.head.appendChild(script);
  }
  function decline(){
    save("decline");
    window["ga-disable-"+id]=true;
    if(window.gtag)window.gtag("consent","update",{analytics_storage:"denied",ad_storage:"denied",ad_user_data:"denied",ad_personalization:"denied"});
    document.cookie.split(";").forEach(function(c){
      var n=c.split("=")[0].trim();
      if(/^_ga(?:_|$)/.test(n)){["","; domain="+location.hostname,"; domain=.contractshield.ca"].forEach(function(d){document.cookie=n+"=; Max-Age=0; path=/"+d;});}
    });
  }
  if(preference()==="allow")start();
  function mount(){
    var root=document.createElement("div");
    root.style.cssText="position:fixed;bottom:12px;right:12px;z-index:10000;max-width:calc(100% - 24px);font:14px/1.45 system-ui,sans-serif;color:#e8eaed";
    var panel=document.createElement("div");
    panel.setAttribute("role","region");panel.setAttribute("aria-label","Analytics privacy choices");
    panel.style.cssText="width:330px;max-width:100%;background:#13161b;border:1px solid #46505b;border-radius:8px;padding:14px;box-sizing:border-box;box-shadow:0 4px 20px #0005;margin-bottom:8px";
    var message=document.createElement("p");message.style.cssText="margin:0 0 10px;color:#e8eaed";
    message.textContent="Optional analytics help us understand which pages are useful. ";
    var link=document.createElement("a");link.href="#analytics-privacy";link.style.color="#87b7ff";link.textContent="Privacy details";message.appendChild(link);panel.appendChild(message);
    function button(label,fn){var el=document.createElement("button");el.type="button";el.textContent=label;el.style.cssText="font:inherit;cursor:pointer;padding:6px 10px;border:1px solid #667485;border-radius:5px;background:#202630;color:#fff;margin:3px";el.onclick=fn;return el;}
    var settings=button("Analytics preferences",function(){panel.hidden=!panel.hidden;settings.setAttribute("aria-expanded",String(!panel.hidden));});
    function close(){panel.hidden=true;settings.setAttribute("aria-expanded","false");settings.focus();}
    panel.appendChild(button("Allow analytics",function(){save("allow");if(started&&window["ga-disable-"+id]){location.reload();return;}start();close();}));
    panel.appendChild(button("Decline",function(){decline();close();}));
    panel.hidden=preference()!==null;
    settings.setAttribute("aria-expanded",String(!panel.hidden));
    root.appendChild(panel);root.appendChild(settings);document.body.appendChild(root);
  }
  if(document.readyState==="loading")document.addEventListener("DOMContentLoaded",mount);else mount();
})();