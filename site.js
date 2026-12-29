/* MapGraft: mobile menu, 3-step sign-up (instant send to the MapGraft leads Worker, with prefilled email to hello@mapgraft.co.uk plus copy-summary fallback), billing toggle, ROI calculator, preview tabs, hero video. */
(function(){
  var main=document.getElementById('main');
  if(main&&!main.hasAttribute('tabindex')) main.setAttribute('tabindex','-1');
  var btn=document.querySelector('.menu-btn'), nav=document.getElementById('site-nav');
  if(btn&&nav){
    btn.addEventListener('click',function(){
      var open=nav.classList.toggle('open');
      btn.setAttribute('aria-expanded',open?'true':'false');
    });
    document.addEventListener('keydown',function(e){ if(e.key==='Escape'&&nav.classList.contains('open')){nav.classList.remove('open');btn.setAttribute('aria-expanded','false');btn.focus();} });
    document.addEventListener('click',function(e){
      if(!nav.classList.contains('open')) return;
      if(nav.contains(e.target)||btn.contains(e.target)) return;
      nav.classList.remove('open');
      btn.setAttribute('aria-expanded','false');
    });
    nav.querySelectorAll('a').forEach(function(a){
      a.addEventListener('click',function(){ nav.classList.remove('open'); btn.setAttribute('aria-expanded','false'); });
    });
  }


  /* Sign-up delivery: POST to the MapGraft leads Worker (stores the lead and returns {ok:true}).
     On success the visitor sees an instant on-page confirmation and the email/copy fallback is hidden.
     If the request fails, times out or is rejected, the mailto:hello@mapgraft.co.uk + Copy details fallback stays visible,
     so a lead is never silently dropped. */
  var LEADS_ENDPOINT='https://mapgraft-leads.srelectrical.workers.dev/';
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
  function showFallback(w,show){ var f=w.querySelector('[data-send-fallback]'); if(f) f.hidden=!show; }
  function sendEnquiry(w){
    var d=enquiryData(w);
    prepareFallback(w,d);
    showFallback(w,true);
    var fbText=w.querySelector('[data-send-fallback] p');
    if(fbText) fbText.innerHTML='<strong>Send your details by email:</strong> it opens your email app with everything filled in, addressed to <a href="mailto:hello@mapgraft.co.uk">hello@mapgraft.co.uk</a>.';
    setStatus(w,'<strong>Sending your details…</strong>');
    var failed=function(){
      showFallback(w,true);
      setStatus(w,'<strong>One last step: send your details to MapGraft.</strong> Tap "Email my details to MapGraft" below. Your email app opens with everything filled in, addressed to hello@mapgraft.co.uk. Your sign-up reaches us once you press send.');
    };
    if(!window.fetch){ failed(); return; }
    var ctrl=('AbortController' in window)?new AbortController():null;
    var timer=setTimeout(function(){ if(ctrl) ctrl.abort(); },12000);
    var payload={plan:d.plan, addon:d.addon, business:d.business, town:d.town, email:d.email, honey:d.honey, page:location.pathname};
    if(/[?&]mgtest=1(&|$)/.test(location.search)) payload.test=true;
    fetch(LEADS_ENDPOINT,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload),signal:ctrl?ctrl.signal:undefined})
      .then(function(r){ return r.json().then(function(j){ return {ok:r.ok, j:j}; },function(){ return {ok:false}; }); })
      .then(function(res){
        clearTimeout(timer);
        if(res.ok && res.j && res.j.ok===true){
          showFallback(w,false);
          setStatus(w,'<strong>Thanks, your sign-up has been sent to MapGraft.</strong> We\'ll reply by email to confirm. You don\'t need to send anything else. Next, follow the Google invite steps below, but only add us as a Manager once we\'ve confirmed your sign-up.');
        } else { failed(); }
      })
      .catch(function(){ clearTimeout(timer); failed(); });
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
    var narrow=window.matchMedia&&window.matchMedia('(max-width: 767px)').matches;
    var saveData=navigator.connection&&navigator.connection.saveData;
    if(reduce||narrow||saveData){ vid.removeAttribute('autoplay'); vid.preload='none'; try{ vid.pause(); }catch(e){} }
    else{
      var mark=function(){ vid.classList.add('is-playing'); };
      vid.addEventListener('playing',mark);
      if(!vid.paused&&vid.readyState>=3) mark();
      var pr=vid.play&&vid.play(); if(pr&&pr.catch) pr.catch(function(){});
    }
  }

  function escHtml(s){
    return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
  }
  function cleanField(s){
    return String(s||'').replace(/https?:\/\/\S+/gi,'').replace(/www\.\S+/gi,'').replace(/<[^>]*>/g,'').replace(/[<>]/g,'').replace(/\s+/g,' ').trim();
  }
  function storeGet(key){
    try{ return JSON.parse(localStorage.getItem(key)||'null'); }catch(e){ return null; }
  }
  function storeSet(key, value){
    try{ localStorage.setItem(key, JSON.stringify(value)); }catch(e){}
  }
  function storeDel(key){
    try{ localStorage.removeItem(key); }catch(e){}
  }
  function showResult(out, focus){
    out.hidden=false;
    if(!out.hasAttribute('tabindex')) out.setAttribute('tabindex','-1');
    if(!out.getAttribute('role')) out.setAttribute('role','status');
    if(focus!==false) out.focus();
  }
  function copyText(text, btn, status, okMsg){
    var ok=function(){ if(btn) btn.textContent='Copied'; if(status) status.textContent=okMsg; };
    var fail=function(){ if(status) status.textContent=text; };
    if(navigator.clipboard&&navigator.clipboard.writeText){ navigator.clipboard.writeText(text).then(ok,fail); }
    else { fail(); }
  }
  function downloadText(filename, text){
    var blob=new Blob([text],{type:'text/plain'});
    var a=document.createElement('a');
    a.href=URL.createObjectURL(blob);
    a.download=filename;
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(function(){ URL.revokeObjectURL(a.href); },1000);
  }
  function printResult(){
    document.body.classList.add('printing-tool');
    window.print();
  }
  window.addEventListener('afterprint',function(){ document.body.classList.remove('printing-tool'); });
  function resultActions(copyLabel){
    return '<div class="actions tool-actions">'+
      '<button class="btn btn-ghost btn-sm" type="button" data-copy-result>'+escHtml(copyLabel||'Copy')+'</button>'+
      '<button class="btn btn-ghost btn-sm" type="button" data-download-result>Download</button>'+
      '<button class="btn btn-ghost btn-sm" type="button" data-print-result>Print</button>'+
      '</div><p data-copy-status class="note" aria-live="polite"></p>';
  }
  function bindResultActions(out, text, filename, okMsg){
    var status=out.querySelector('[data-copy-status]');
    var copy=out.querySelector('[data-copy-result]');
    var down=out.querySelector('[data-download-result]');
    var print=out.querySelector('[data-print-result]');
    if(copy) copy.addEventListener('click',function(){ copyText(text, copy, status, okMsg); });
    if(down) down.addEventListener('click',function(){ downloadText(filename, text); if(status) status.textContent='Downloaded. The file stays on this device.'; });
    if(print) print.addEventListener('click',printResult);
  }
  function rememberForm(form, key){
    var saved=storeGet(key);
    if(saved&&typeof saved==='object'){
      Object.keys(saved).forEach(function(name){
        var fields=form.querySelectorAll('[name="'+name+'"]');
        fields.forEach(function(field){
          if(field.type==='checkbox') field.checked=Array.isArray(saved[name]) && saved[name].indexOf(field.value)!==-1;
          else if(typeof saved[name]==='string') field.value=saved[name];
        });
      });
    }
    function snapshot(){
      var data={};
      form.querySelectorAll('input, select, textarea').forEach(function(field){
        if(!field.name) return;
        if(field.type==='checkbox'){
          if(!data[field.name]) data[field.name]=[];
          if(field.checked) data[field.name].push(field.value);
        }else data[field.name]=field.value;
      });
      storeSet(key, data);
    }
    form.addEventListener('input',snapshot);
    form.addEventListener('change',snapshot);
    form.addEventListener('reset',function(){ storeDel(key); });
    return snapshot;
  }

  /* GBP health check: local ticks only, not a ranking score */
  document.querySelectorAll('[data-health-check]').forEach(function(box){
    var form=box.querySelector('[data-health-form]');
    var out=box.querySelector('[data-health-result]');
    if(!form||!out) return;
    var key='mapgraft-health-check';
    var saved=storeGet(key);
    if(saved&&saved.ticks){
      form.querySelectorAll('input[type=checkbox]').forEach(function(input){
        input.checked=saved.ticks.indexOf(input.name)!==-1;
      });
    }
    function saveTicks(){
      var ticks=[];
      form.querySelectorAll('input[type=checkbox]').forEach(function(input){ if(input.checked) ticks.push(input.name); });
      storeSet(key,{ticks:ticks});
    }
    form.addEventListener('change',saveTicks);
    function showGaps(focus){
      saveTicks();
      var rows=Array.prototype.slice.call(form.querySelectorAll('.check-row'));
      var done=[], gaps=[];
      rows.forEach(function(row){
        var input=row.querySelector('input[type=checkbox]');
        var title=(row.querySelector('strong')||{}).textContent||'';
        var link=row.querySelector('a');
        var item=escHtml(title)+(link?' — <a href="'+escHtml(link.getAttribute('href'))+'">'+escHtml(link.textContent)+'</a>':'');
        if(input&&input.checked) done.push(title); else gaps.push({html:item, text:title});
      });
      var html='<p><strong>'+done.length+' of '+rows.length+' basics ticked.</strong> This count is not a ranking score.</p>';
      if(!done.length) html+='<p>Nothing is ticked yet. Leave an item unticked if you are not sure.</p>';
      if(gaps.length){
        html+='<h3>Gaps to look at</h3><ul>'+gaps.map(function(g){return '<li>'+g.html+'</li>';}).join('')+'</ul>';
      }else{
        html+='<p>Every listed basic is ticked. Keep the profile accurate and reply to new reviews as they arrive.</p>';
      }
      var plain='GBP health check\n'+done.length+' of '+rows.length+' basics ticked. This count is not a ranking score.\n';
      if(gaps.length) plain+='\nGaps:\n'+gaps.map(function(g){return '- '+g.text;}).join('\n')+'\n';
      else plain+='\nEvery listed basic is ticked.\n';
      html+='<p class="note">Ticks are saved in this browser on this device. MapGraft does not receive them.</p>';
      html+=resultActions('Copy gaps');
      out.innerHTML=html;
      bindResultActions(out, plain, 'mapgraft-health-check.txt', 'Copied. This list is not a ranking score.');
      showResult(out, focus);
    }
    form.addEventListener('submit',function(e){
      e.preventDefault();
      showGaps();
    });
    if(saved&&saved.ticks&&saved.ticks.length) showGaps(false);
    form.addEventListener('reset',function(){
      storeDel(key);
      out.hidden=true;
      out.innerHTML='';
    });
  });

  /* Review request templates: example wording only */
  document.querySelectorAll('[data-review-templates]').forEach(function(box){
    var form=box.querySelector('[data-review-form]');
    var out=box.querySelector('[data-review-result]');
    if(!form||!out) return;
    form.noValidate=true;
    rememberForm(form,'mapgraft-review-templates');
    function val(name){ var i=form.querySelector('[name='+name+']'); return cleanField(i?i.value:''); }
    form.addEventListener('submit',function(e){
      e.preventDefault();
      var trade=val('trade'), town=val('town'), job=val('job'), customer=val('customer');
      if(!trade||!town||!job){
        out.innerHTML='<p>Add your trade, town and the job to draft the example messages.</p>';
        showResult(out);
        return;
      }
      var hello=customer?('Hi '+customer+', '):'Hi, ';
      var article=/^[aeiou]/i.test(trade)?'an ':'a ';
      var sms='[Example] '+hello+'thanks again for having us out for the '+job+' in '+town+'. If you have a minute, an honest Google review helps other local customers find '+article+trade+': [your review link]. No problem if you would rather not.';
      var email='[Example] Subject: Thanks for the '+job+'\n\n'+hello+'thanks for choosing us for the '+job+' in '+town+'. If you are happy to share an honest review on Google, here is the link: [your review link]. It helps other people nearby see recent work. Thanks either way.';
      out.innerHTML='<p class="note">These are example templates, not messages from real customers. Replace [your review link] with the link from Google Business Profile. Do not offer a reward for a review.</p>'+
        '<h3>Example SMS</h3><textarea id="rt-sms" readonly></textarea>'+
        '<div class="actions tool-actions"><button class="btn btn-ghost btn-sm" type="button" data-copy-target="rt-sms">Copy SMS</button></div>'+
        '<h3>Example WhatsApp</h3><textarea id="rt-wa" readonly></textarea>'+
        '<div class="actions tool-actions"><button class="btn btn-ghost btn-sm" type="button" data-copy-target="rt-wa">Copy WhatsApp</button></div>'+
        '<h3>Example email</h3><textarea id="rt-email" readonly></textarea>'+
        '<div class="actions tool-actions"><button class="btn btn-ghost btn-sm" type="button" data-copy-target="rt-email">Copy email</button>'+
        '<button class="btn btn-ghost btn-sm" type="button" data-download-all>Download all</button>'+
        '<button class="btn btn-ghost btn-sm" type="button" data-print-result>Print</button></div>'+
        '<p data-copy-status class="note" aria-live="polite"></p>';
      out.querySelector('#rt-sms').value=sms;
      out.querySelector('#rt-wa').value=sms;
      out.querySelector('#rt-email').value=email;
      var status=out.querySelector('[data-copy-status]');
      out.querySelectorAll('[data-copy-target]').forEach(function(btn){
        btn.addEventListener('click',function(){
          var t=document.getElementById(btn.getAttribute('data-copy-target'));
          copyText(t?t.value:'', btn, status, 'Copied. Paste it into your message and add the review link.');
        });
      });
      out.querySelector('[data-download-all]').addEventListener('click',function(){
        downloadText('mapgraft-review-request.txt', sms+'\n\n'+email+'\n');
        if(status) status.textContent='Downloaded. The file stays on this device.';
      });
      out.querySelector('[data-print-result]').addEventListener('click',printResult);
      showResult(out);
    });
    form.addEventListener('reset',function(){
      out.hidden=true;
      out.innerHTML='';
    });
  });

  /* Category picker: suggestions only, confirm live names in Google */
  var CATEGORY_MAP={
    electrician:{primary:'Electrician',secondary:[]},
    plumber:{primary:'Plumber',secondary:[]},
    heating:{primary:'Heating contractor',secondary:['Plumber']},
    roofer:{primary:'Roofing contractor',secondary:[]},
    builder:{primary:'General contractor',secondary:['Construction company']},
    security:{primary:'Security system installer',secondary:['Security service']},
    ev:{primary:'Electric vehicle charging station contractor',secondary:['Electrician']},
    solar:{primary:'Solar energy contractor',secondary:[]}
  };
  var EXTRA_MAP={
    ev:'Electric vehicle charging station contractor',
    solar:'Solar energy contractor',
    alarms:'Security system installer',
    boilers:'Heating contractor',
    bathrooms:'Bathroom fitter',
    extensions:'General contractor'
  };
  document.querySelectorAll('[data-category-picker]').forEach(function(form){
    var out=document.querySelector('[data-category-result]');
    if(!out) return;
    form.noValidate=true;
    rememberForm(form,'mapgraft-category-picker');
    form.addEventListener('submit',function(e){
      e.preventDefault();
      var trade=(form.querySelector('[name=trade]')||{}).value||'';
      if(!trade||!CATEGORY_MAP[trade]){
        out.innerHTML='<p>Choose a main trade to see suggested categories.</p>';
        showResult(out);
        return;
      }
      var extras=Array.prototype.slice.call(form.querySelectorAll('[name=extra]:checked')).map(function(i){return i.value;});
      var primary=CATEGORY_MAP[trade].primary;
      var secondary=CATEGORY_MAP[trade].secondary.slice();
      extras.forEach(function(extra){
        var label=EXTRA_MAP[extra];
        if(label&&label!==primary&&secondary.indexOf(label)===-1) secondary.push(label);
      });
      var plain='Suggested primary category: '+primary+'\n';
      if(secondary.length) plain+='Possible secondary categories:\n'+secondary.map(function(s){return '- '+s;}).join('\n')+'\n';
      else plain+='No extra secondary categories suggested.\n';
      plain+='\nThese are starting suggestions, not official Google category IDs. Confirm the current names in Google Business Profile.\n';
      var html='<p class="note">These are starting suggestions, not official Google category IDs. Confirm the current names in Google Business Profile. Only keep a secondary category for work you actually do.</p>';
      html+='<h3>Suggested primary category</h3><p><strong>'+escHtml(primary)+'</strong></p>';
      if(secondary.length){
        html+='<h3>Possible secondary categories</h3><ul>'+secondary.map(function(s){return '<li>'+escHtml(s)+'</li>';}).join('')+'</ul>';
      }else{
        html+='<p>No extra secondary categories suggested. Add one only if you regularly do related work.</p>';
      }
      html+='<p><a href="/google-business-profile-categories-for-trades/">Read the categories guide</a></p>';
      html+=resultActions('Copy suggestions');
      out.innerHTML=html;
      bindResultActions(out, plain, 'mapgraft-category-suggestions.txt', 'Copied. Confirm the live names in Google before you change the profile.');
      showResult(out);
    });
    form.addEventListener('reset',function(){ out.hidden=true; out.innerHTML=''; });
  });

  /* Post drafts: labelled examples only */
  document.querySelectorAll('[data-post-drafts]').forEach(function(form){
    var out=document.querySelector('[data-post-result]');
    if(!out) return;
    form.noValidate=true;
    rememberForm(form,'mapgraft-post-drafts');
    function val(name){ var i=form.querySelector('[name='+name+']'); return cleanField(i?i.value:''); }
    form.addEventListener('submit',function(e){
      e.preventDefault();
      var trade=val('trade'), town=val('town'), topic=(form.querySelector('[name=topic]')||{}).value||'', job=val('job');
      if(!trade||!town||!topic){
        out.innerHTML='<p>Add your trade, town and a topic to draft an example post.</p>';
        showResult(out);
        return;
      }
      var article=/^[aeiou]/i.test(trade)?'an ':'a ';
      var detail=job||('the work '+article+trade+' is usually booked for');
      var body;
      if(topic==='seasonal'){
        body='[Example] Seasonal work is picking up for '+trade+' jobs around '+town+'. If you need '+detail+', message through this profile with the job and your town.';
      }else if(topic==='job'){
        body='[Example] We are taking bookings for '+detail+' in '+town+' and nearby. Send a short description of the job through this profile and we will tell you the next step.';
      }else if(topic==='hours'){
        body='[Example] Booking update for '+town+': we are answering '+trade+' enquiries during the hours shown on this profile. If you need '+detail+', message with the job details.';
      }else{
        body='[Example] We cover '+town+' and nearby for '+trade+' work, including '+detail+'. Message through this profile with the job and your town.';
      }
      out.innerHTML='<p class="note">This is an example draft, not a post from a real job. Edit it so every detail is true before you publish. Do not invent reviews, offers or rankings.</p>'+
        '<h3>Example post</h3><textarea id="pd-post" readonly></textarea>'+
        resultActions('Copy post');
      out.querySelector('#pd-post').value=body;
      bindResultActions(out, body, 'mapgraft-post-draft.txt', 'Copied. Edit the draft so it matches a real job before you publish.');
      showResult(out);
    });
    form.addEventListener('reset',function(){ out.hidden=true; out.innerHTML=''; });
  });

  /* Service list: labelled example jobs only */
  document.querySelectorAll('[data-service-list]').forEach(function(form){
    var out=document.querySelector('[data-service-result]');
    if(!out) return;
    form.noValidate=true;
    var trade=form.querySelector('[name=trade]');
    function showJobs(){
      var value=trade?trade.value:'';
      form.querySelectorAll('[data-trade-jobs]').forEach(function(box){
        var on=box.getAttribute('data-trade-jobs')===value;
        box.hidden=!on;
        if(!on) box.querySelectorAll('input[type=checkbox]').forEach(function(i){ i.checked=false; });
      });
    }
    rememberForm(form,'mapgraft-service-list');
    if(trade) trade.addEventListener('change',function(){
      showJobs();
      out.hidden=true;
      out.innerHTML='';
    });
    showJobs();
    var saved=storeGet('mapgraft-service-list');
    if(saved&&saved.job&&trade&&trade.value){
      form.querySelectorAll('[data-trade-jobs]:not([hidden]) input[type=checkbox]').forEach(function(input){
        input.checked=saved.job.indexOf(input.value)!==-1;
      });
    }
    form.addEventListener('submit',function(e){
      e.preventDefault();
      var value=trade?trade.value:'';
      var jobs=Array.prototype.slice.call(form.querySelectorAll('[data-trade-jobs]:not([hidden]) input[type=checkbox]:checked')).map(function(i){ return i.value; });
      if(!value||!jobs.length){
        out.innerHTML='<p>Choose a trade and tick at least one job you actually do.</p>';
        showResult(out);
        return;
      }
      var lines=jobs.map(function(job){ return '- '+job; }).join('\n');
      var text='[Example] '+value+' services\n'+lines+'\n\nEdit this list so it only includes work you do. Do not add a price or phone number to a custom service name.';
      out.innerHTML='<p class="note">This is an example list, not a live Google profile. Add or remove jobs before you copy them into Edit services.</p>'+
        '<h3>Example service list</h3><textarea id="sl-list" readonly></textarea>'+
        resultActions('Copy list')+
        '<p><a href="/google-business-profile-services/">Read the services guide</a></p>';
      out.querySelector('#sl-list').value=text;
      bindResultActions(out, text, 'mapgraft-service-list.txt', 'Copied. Edit the list so every job is real before you add it to Google.');
      showResult(out);
    });
    form.addEventListener('reset',function(){
      out.hidden=true; out.innerHTML='';
      setTimeout(showJobs,0);
    });
  });

  /* Review reply drafts: labelled examples only */
  document.querySelectorAll('[data-review-replies]').forEach(function(form){
    var out=document.querySelector('[data-reply-result]');
    if(!out) return;
    form.noValidate=true;
    rememberForm(form,'mapgraft-review-replies');
    function val(name){ var i=form.querySelector('[name='+name+']'); return cleanField(i?i.value:''); }
    form.addEventListener('submit',function(e){
      e.preventDefault();
      var kind=(form.querySelector('[name=kind]')||{}).value||'';
      var job=val('job'), name=val('name');
      if(!kind){
        out.innerHTML='<p>Choose the kind of review to draft an example reply.</p>';
        showResult(out);
        return;
      }
      var thanks=name?('Thanks, '+name+'.'):'Thanks for the review.';
      var body;
      if(kind==='critical'){
        body='[Example] '+thanks+' Sorry this did not go as it should. Please call or email so we can look at what happened.';
      }else if(kind==='short'){
        body='[Example] '+thanks+' '+(job?('Glad the '+job+' was useful.'):'Glad the work was useful.');
      }else{
        body='[Example] '+thanks+' '+(job?('Glad the '+job+' went smoothly.'):'Glad we could help.');
      }
      out.innerHTML='<p class="note">This is an example draft, not a reply to a real customer. Edit it so it matches the review, and leave out addresses, phone numbers and invoice details.</p>'+
        '<h3>Example reply</h3><textarea id="rr-reply" readonly></textarea>'+
        resultActions('Copy reply')+
        '<p><a href="/google-review-replies-for-trades/">Read the review replies guide</a></p>';
      out.querySelector('#rr-reply').value=body;
      bindResultActions(out, body, 'mapgraft-review-reply.txt', 'Copied. Edit the draft so it matches the real review before you post it.');
      showResult(out);
    });
    form.addEventListener('reset',function(){ out.hidden=true; out.innerHTML=''; });
  });

  /* Description drafts: labelled examples, 750 character limit */
  document.querySelectorAll('[data-description-drafts]').forEach(function(form){
    var out=document.querySelector('[data-description-result]');
    if(!out) return;
    form.noValidate=true;
    rememberForm(form,'mapgraft-description-drafts');
    function val(name){ var i=form.querySelector('[name='+name+']'); return i?i.value.trim():''; }
    form.addEventListener('submit',function(e){
      e.preventDefault();
      var raw=val('trade')+' '+val('jobs')+' '+val('area')+' '+val('years');
      var trade=cleanField(val('trade')), jobs=cleanField(val('jobs')), area=cleanField(val('area')), years=cleanField(val('years'));
      if(!trade||!jobs||!area){
        out.innerHTML='<p>Add the trade, the main jobs and the area you cover.</p>';
        showResult(out);
        return;
      }
      if(years && !/^\d{1,3}$/.test(years)){
        out.innerHTML='<p>Years trading should be a number, or left blank if you do not want to include it.</p>';
        showResult(out);
        return;
      }
      var article=/^[aeiou]/i.test(trade)?'an ':'a ';
      var body='We are '+article+trade+' covering '+jobs+' in '+area+' and nearby. We explain the work before we start, and we leave the work area tidy. Call during the hours on this profile to book a visit.';
      if(years) body='We are '+article+trade+' covering '+jobs+' in '+area+' and nearby. We have been trading for '+years+' years. We explain the work before we start, and we leave the work area tidy. Call during the hours on this profile to book a visit.';
      if(body.length>750) body=body.slice(0,747).replace(/\s+\S*$/,'')+'...';
      var stripped=/https?:\/\/|www\./i.test(raw);
      out.innerHTML='<p class="note">This is an example draft, not text from a real profile. Edit it so every detail is true. Do not add a link, price or offer.'+(stripped?' A web address was left out, because Google does not allow URLs in the description.':'')+'</p>'+
        '<p><strong>'+body.length+' of 750 characters.</strong></p>'+
        '<h3>Example description</h3><p class="note">[Example]</p><textarea id="dd-desc" readonly></textarea>'+
        '<p class="note">The copied text does not include the [Example] label. Edit it so every detail is true before you save it on Google.</p>'+
        resultActions('Copy description')+
        '<p><a href="/google-business-profile-description/">Read the description guide</a></p>';
      out.querySelector('#dd-desc').value=body;
      bindResultActions(out, body, 'mapgraft-description-draft.txt', 'Copied. Edit the draft so every detail is true before you save it on Google.');
      showResult(out);
    });
    form.addEventListener('reset',function(){ out.hidden=true; out.innerHTML=''; });
  });

  /* Map Pack rank log: records only what the user typed */
  document.querySelectorAll('[data-rank-log]').forEach(function(form){
    var out=document.querySelector('[data-rank-result]');
    if(!out) return;
    form.noValidate=true;
    var key='mapgraft-rank-log';
    var saved=storeGet(key);
    var labels={appeared:'Appeared in the local results', missing:'Did not appear in the local results', unsure:'Could not tell'};
    var entries=Array.isArray(saved)?saved.filter(function(e){ return e&&e.query&&e.place&&e.date&&labels[e.seen]; }):[];
    function val(name){ var i=form.querySelector('[name='+name+']'); return cleanField(i?i.value:''); }
    function logText(){
      var lines=entries.map(function(e, i){
        return (i+1)+'. [Example log] '+e.date+' | from '+e.place+' | searched "'+e.query+'" | '+labels[e.seen]+(e.note?(' | '+e.note):'');
      });
      return lines.join('\n')+'\n\nThis log records only what was entered. It is not a ranking score, and one search is not a fixed position for every customer.';
    }
    function render(message, focus){
      if(!entries.length){
        out.innerHTML=(message?'<p>'+escHtml(message)+'</p>':'')+'<p>No checks saved yet. Add a search you actually ran. The log stays on this device.</p>';
        showResult(out, focus);
        return;
      }
      var html=(message?'<p>'+escHtml(message)+'</p>':'')+
        '<p class="note">These notes stay in this browser on this device. MapGraft does not receive them. This log is not a ranking score.</p>'+
        '<ol class="rank-log">'+entries.map(function(e,i){
          return '<li><strong>'+escHtml(e.query)+'</strong><span>From '+escHtml(e.place)+' on '+escHtml(e.date)+'</span><span>'+escHtml(labels[e.seen]||'')+'</span>'+(e.note?'<span>'+escHtml(e.note)+'</span>':'')+'<button class="btn btn-ghost btn-sm" type="button" data-remove-entry="'+i+'">Remove this check</button></li>';
        }).join('')+'</ol>'+
        '<h3>Copyable log</h3><textarea id="rl-log" readonly></textarea>'+
        resultActions('Copy log')+
        '<p><a href="/track-map-pack-rankings-honestly/">Read the honest Map Pack checks guide</a></p>';
      out.innerHTML=html;
      out.querySelector('#rl-log').value=logText();
      bindResultActions(out, logText(), 'mapgraft-rank-log.txt', 'Copied. Keep the place and date with each check.');
      out.querySelectorAll('[data-remove-entry]').forEach(function(btn){
        btn.addEventListener('click',function(){
          entries.splice(+btn.getAttribute('data-remove-entry'),1);
          storeSet(key, entries);
          render();
        });
      });
      showResult(out, focus);
    }
    render(null, false);
    form.addEventListener('submit',function(e){
      e.preventDefault();
      var query=val('query'), place=val('place'), date=val('date'), seen=(form.querySelector('[name=seen]')||{}).value||'', note=val('note');
      if(!query||!place||!date||!labels[seen]){
        render('Add the search, the place you searched from, the date, and what you saw.');
        return;
      }
      entries.push({query:query, place:place, date:date, seen:seen, note:note});
      storeSet(key, entries);
      form.querySelectorAll('input, select').forEach(function(field){ field.value=''; });
      render();
    });
    form.addEventListener('reset',function(){
      entries=[];
      storeDel(key);
      render();
    });
  });

  /* Guide and tool search */
  document.querySelectorAll('[data-guide-search]').forEach(function(input){
    var scope=document.querySelector(input.getAttribute('data-guide-search'))||document;
    var empty=document.querySelector('[data-search-empty]');
    function run(){
      var q=input.value.trim().toLowerCase();
      var shown=0;
      scope.querySelectorAll('.related .card').forEach(function(card){
        var hit=!q || card.textContent.toLowerCase().indexOf(q)!==-1;
        card.hidden=!hit;
        if(hit) shown++;
      });
      scope.querySelectorAll('section').forEach(function(section){
        var cards=section.querySelectorAll('.related .card');
        if(!cards.length) return;
        var any=Array.prototype.some.call(cards,function(card){ return !card.hidden; });
        section.hidden=!!q && !any;
      });
      if(empty) empty.hidden=!(q && shown===0);
    }
    input.addEventListener('input', run);
  });
})();
