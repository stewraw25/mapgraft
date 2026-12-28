/* MapGraft: mobile menu, 3-step sign-up (prefilled email to hello@mapgraft.co.uk plus copy-summary fallback), billing toggle, ROI calculator, preview tabs, hero video. */
(function(){
  var btn=document.querySelector('.menu-btn'), nav=document.getElementById('site-nav');
  if(btn&&nav){
    btn.addEventListener('click',function(){
      var open=nav.classList.toggle('open');
      btn.setAttribute('aria-expanded',open?'true':'false');
    });
    document.addEventListener('keydown',function(e){ if(e.key==='Escape'&&nav.classList.contains('open')){nav.classList.remove('open');btn.setAttribute('aria-expanded','false');btn.focus();} });
  }


  /* Sign-up delivery: POST to FormSubmit (delivers to hello@mapgraft.co.uk). The email + copy fallback is always shown,
     so a lead is never silently dropped if the form service fails. */
  function enquiryData(w){
    var plan=(w.querySelector('input[type=radio]:checked')||{}).value||'';
    var addon=w.querySelector('input[type=checkbox][name=signup-addon]');
    var g=function(n){ var i=w.querySelector('input[name='+n+']'); return i?i.value.trim():''; };
    return {plan:plan, addon:addon&&addon.checked?'Yes':'No', business:g('business'), town:g('town'), email:g('email'), honey:g('_honey')};
  }
  function enquiryText(d){
    return 'MapGraft sign-up\n\nPlan: '+d.plan+'\nMissed-call text-back: '+d.addon+'\nBusiness: '+d.business+'\nTown: '+d.town+'\nEmail: '+d.email+'\n';
  }
  function setStatus(w,html){ var s=w.querySelector('[data-send-status] span'); if(s) s.innerHTML=html; }
  function prepareFallback(w,d){
    var text=enquiryText(d);
    var a=w.querySelector('[data-mailto]');
    if(a) a.href='mailto:hello@mapgraft.co.uk?subject='+encodeURIComponent('MapGraft sign-up: '+d.business)+'&body='+encodeURIComponent(text);
    var c=w.querySelector('[data-copy]');
    if(c&&!c.dataset.bound){
      c.dataset.bound='1';
      c.addEventListener('click',function(){
        var t=enquiryText(enquiryData(w)), st=w.querySelector('[data-copy-status]');
        var ok=function(){ if(st) st.textContent='Copied. Paste it into an email to hello@mapgraft.co.uk.'; };
        var fail=function(){ if(st) st.textContent=t; };
        if(navigator.clipboard&&navigator.clipboard.writeText){ navigator.clipboard.writeText(t).then(ok,fail); } else { fail(); }
      });
    }
  }
  function sendEnquiry(w){
    var d=enquiryData(w);
    prepareFallback(w,d);
    /* Static hosting: the enquiry reaches MapGraft when the visitor sends the prefilled email.
       The email button and copy button are always shown, so a lead is never silently dropped. */
    setStatus(w,'<strong>One last step: send your details to MapGraft.</strong> Tap "Email my details to MapGraft" below. Your email app opens with everything filled in, addressed to hello@mapgraft.co.uk. Your sign-up reaches us once you press send.');
  }
  /* Sign-up wizard */
  var planMap={standard:'Standard £49/mo',pro:'Pro £89/mo',multi:'Multi-Van / Multi-Area £149/mo',
               core:'Standard £49/mo',growth:'Pro £89/mo'};
  var wanted=planMap[(new URLSearchParams(location.search).get('plan')||'').toLowerCase()];
  document.querySelectorAll('[data-wizard]').forEach(function(w){
    var panels=w.querySelectorAll('.wiz-panel'), inds=w.querySelectorAll('[data-step-ind]'), step=1;
    if(wanted){ var r=Array.prototype.find.call(w.querySelectorAll('input[type=radio]'),function(i){return i.value===wanted;}); if(r) r.checked=true; }
    function show(n){
      step=n;
      panels.forEach(function(p){ p.hidden = (+p.dataset.step!==n); });
      inds.forEach(function(li){ var s=+li.dataset.stepInd; li.classList.toggle('current',s===n); li.classList.toggle('done',s<n); if(s===n) li.setAttribute('aria-current','step'); else li.removeAttribute('aria-current'); });
      if(n===3){
        var plan=(w.querySelector('input[type=radio]:checked')||{}).value||'';
        var addon=w.querySelector('input[type=checkbox]');
        var biz=w.querySelector('input[name=business]'), town=w.querySelector('input[name=town]');
        var box=w.querySelector('[data-summary]'); box.textContent='';
        [['Plan',plan],['Add-on',addon&&addon.checked?'Missed-call text-back (price TBC)':''],['Business',biz?biz.value.trim():''],['Town',town?town.value.trim():'']].forEach(function(kv){
          if(!kv[1]) return; var s=document.createElement('span'); s.appendChild(document.createTextNode(kv[0]+': ')); var b=document.createElement('b'); b.textContent=kv[1]; s.appendChild(b); box.appendChild(s);
        });
      }
    }
    w.querySelectorAll('[data-next]').forEach(function(b){ b.addEventListener('click',function(){ show(step+1); }); });
    w.querySelectorAll('[data-back]').forEach(function(b){ b.addEventListener('click',function(){ show(step-1); }); });
    w.querySelectorAll('[data-restart]').forEach(function(b){ b.addEventListener('click',function(){ var f=w.querySelector('form'); if(f) f.reset(); show(1); }); });
    var form=w.querySelector('form[data-details]');
    if(form){
      form.addEventListener('submit',function(e){
        e.preventDefault();
        var ok=true, first=null;
        form.querySelectorAll('input[required]').forEach(function(inp){
          var field=inp.closest('.field'); var valid=inp.value.trim()!=='' && (inp.type!=='email' || /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(inp.value.trim()));
          field.classList.toggle('invalid',!valid); inp.setAttribute('aria-invalid',valid?'false':'true');
          if(!valid){ ok=false; if(!first) first=inp; }
        });
        if(!ok){ first.focus(); return; }
        sendEnquiry(w);
        show(3);
      });
      form.querySelectorAll('input').forEach(function(inp){ inp.addEventListener('input',function(){ inp.closest('.field').classList.remove('invalid'); }); });
    }
    show(1);
  });

  /* Monthly / annual billing toggle: annual = 10 months' price (save 2 months) */
  var monthly={standard:49,pro:89,multi:149};
  function gbp(n){ return '£'+Math.round(n).toLocaleString('en-GB'); }
  document.querySelectorAll('[data-billing]').forEach(function(b){
    var plans=b.parentElement.querySelectorAll('.plan[data-plan]');
    function set(mode){
      b.querySelectorAll('[data-bill]').forEach(function(x){ x.setAttribute('aria-pressed',x.dataset.bill===mode?'true':'false'); });
      plans.forEach(function(p){
        var m=monthly[p.dataset.plan]; if(!m) return;
        var price=p.querySelector('[data-price]'), per=p.querySelector('[data-per]'), billed=p.querySelector('[data-billed]');
        if(mode==='annual'){
          price.textContent=gbp(m*10); per.textContent='/ year';
          billed.innerHTML='Works out at <b>'+gbp(m*10/12)+'/mo</b> · 2 months free · 30-day money-back guarantee';
        }else{
          price.textContent=gbp(m); per.textContent='/ month';
          billed.textContent='Billed monthly · cancel by email';
        }
      });
    }
    b.querySelectorAll('[data-bill]').forEach(function(x){ x.addEventListener('click',function(){ set(x.dataset.bill); }); });
    set('monthly');
  });

  /* ROI calculator (illustrative) */
  var PRO=89;
  document.querySelectorAll('[data-roi]').forEach(function(r){
    var trade=r.querySelector('[data-roi-trade]'), val=r.querySelector('[data-roi-val]'), jobs=r.querySelector('[data-roi-jobs]');
    var valOut=r.querySelector('[data-roi-valout]'), jobsOut=r.querySelector('[data-roi-jobsout]');
    var rev=r.querySelector('[data-roi-rev]'), ratio=r.querySelector('[data-roi-ratio]'), pay=r.querySelector('[data-roi-payback]');
    function months(n){ var m=Math.round(n*10)/10; return (m%1===0?m.toFixed(0):m.toFixed(1))+(m===1?' month':' months'); }
    function update(){
      var v=+val.value, j=+jobs.value;
      valOut.textContent=gbp(v); jobsOut.textContent=String(j);
      var total=v*j;
      rev.textContent=gbp(total);
      ratio.textContent=(total/PRO).toFixed(1)+'×';
      var m=Math.max(0.1,Math.round(v/PRO*10)/10);
      pay.textContent='1 average '+gbp(v)+' job pays for '+months(m)+' of MapGraft Pro'+(j>1?', and '+j+' extra jobs a month would bring in about '+gbp(total)+'.':'.');
    }
    trade.addEventListener('change',function(){ if(trade.value!=='custom'){ val.value=trade.value; } update(); });
    val.addEventListener('input',function(){
      var match=Array.prototype.find.call(trade.options,function(o){return o.value===val.value;});
      trade.value=match?match.value:'custom'; update();
    });
    jobs.addEventListener('input',update);
    update();
  });

  /* Preview widget tabs */
  document.querySelectorAll('[data-preview]').forEach(function(pw){
    var tabs=Array.prototype.slice.call(pw.querySelectorAll('[role=tab]'));
    function select(t,focus){
      tabs.forEach(function(x){
        var on=x===t; x.setAttribute('aria-selected',on?'true':'false'); x.tabIndex=on?0:-1;
        var p=document.getElementById(x.getAttribute('aria-controls')); if(p) p.hidden=!on;
      });
      if(focus) t.focus();
    }
    tabs.forEach(function(t,i){
      t.addEventListener('click',function(){ select(t); });
      t.addEventListener('keydown',function(e){
        var n=null;
        if(e.key==='ArrowRight') n=tabs[(i+1)%tabs.length];
        if(e.key==='ArrowLeft') n=tabs[(i-1+tabs.length)%tabs.length];
        if(e.key==='Home') n=tabs[0];
        if(e.key==='End') n=tabs[tabs.length-1];
        if(n){ e.preventDefault(); select(n,true); }
      });
    });
    var subs=pw.querySelectorAll('[data-trade]');
    function showTrade(k){
      subs.forEach(function(s){ s.setAttribute('aria-pressed',s.dataset.trade===k?'true':'false'); });
      pw.querySelectorAll('[data-trade-post]').forEach(function(p){ p.hidden=p.dataset.tradePost!==k; });
    }
    subs.forEach(function(s){ s.addEventListener('click',function(){ showTrade(s.dataset.trade); }); });
    if(subs.length) showTrade('elec');
  });

  /* Hero video: fade in once playing; stay on the poster for reduced motion or if autoplay is blocked */
  var vid=document.querySelector('.hero-video');
  if(vid){
    var reduce=window.matchMedia&&window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    if(reduce){ vid.removeAttribute('autoplay'); try{ vid.pause(); }catch(e){} }
    else{
      var mark=function(){ vid.classList.add('is-playing'); };
      vid.addEventListener('playing',mark);
      if(!vid.paused&&vid.readyState>=3) mark();
      var pr=vid.play&&vid.play(); if(pr&&pr.catch) pr.catch(function(){});
    }
  }
})();
