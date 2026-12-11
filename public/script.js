// HuLux Innovations — shared interactions
(function(){
  var es = document.documentElement.lang === 'es';
  var EMAIL = 'lisettediazsantiago@huluxinnovations.com';

  // sticky nav background on scroll
  var nav = document.querySelector('.nav');
  var onScroll = function(){ if(nav) nav.classList.toggle('scrolled', window.scrollY > 30); };
  onScroll(); window.addEventListener('scroll', onScroll, {passive:true});

  // mobile menu: button state, Escape to close, focus back to the button
  var toggle = document.querySelector('.nav-toggle');
  var menu = document.getElementById('mobile-menu');
  if(toggle && menu){
    var setOpen = function(open, returnFocus){
      menu.classList.toggle('open', open);
      toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
      toggle.setAttribute('aria-label', open ? toggle.dataset.closeLabel : toggle.dataset.openLabel);
      if(open){ var first = menu.querySelector('a'); if(first) setTimeout(function(){ first.focus(); }, 50); }
      else if(returnFocus){ toggle.focus(); }
    };
    toggle.addEventListener('click', function(){ setOpen(!menu.classList.contains('open'), false); });
    menu.querySelectorAll('a').forEach(function(a){ a.addEventListener('click', function(){ setOpen(false, false); }); });
    document.addEventListener('keydown', function(e){
      if(e.key === 'Escape' && menu.classList.contains('open')){ setOpen(false, true); }
    });
  }

  // scroll reveal (content is visible without JavaScript)
  if('IntersectionObserver' in window){
    var io = new IntersectionObserver(function(entries){
      entries.forEach(function(e){ if(e.isIntersecting){ e.target.classList.add('in'); io.unobserve(e.target); } });
    }, {threshold:.1});
    document.querySelectorAll('.reveal').forEach(function(el,i){
      el.style.transitionDelay = (Math.min(i%6,5)*70) + 'ms';
      io.observe(el);
    });
  } else {
    document.querySelectorAll('.reveal').forEach(function(el){ el.classList.add('in'); });
  }

  // contact page: preselect the topic from ?topic=
  var topic = new URLSearchParams(location.search).get('topic');
  if(topic){
    var opt = document.querySelector('#f-interest option[data-topic="' + topic.replace(/[^a-z-]/g,'') + '"]');
    if(opt){ opt.selected = true; }
  }

  // Formspree forms: submit in place (a normal POST still works without JavaScript)
  document.querySelectorAll('form.intake').forEach(function(form){
    form.addEventListener('submit', async function(e){
      e.preventDefault();
      var status = form.querySelector('.form-status');
      var btn = form.querySelector('button[type=submit]');
      var label = btn ? (btn.dataset.label || (btn.dataset.label = btn.textContent)) : '';
      var errMsg = form.dataset.err || (es ? 'Algo salió mal. Intente de nuevo o escriba a ' + EMAIL + '.' : 'Something went wrong. Please try again, or email ' + EMAIL + '.');
      var netMsg = form.dataset.neterr || (es ? 'Error de conexión. Intente de nuevo o escriba a ' + EMAIL + '.' : 'Network error. Please try again, or email ' + EMAIL + '.');
      if(status){ status.className='form-status'; status.textContent=''; }
      if(btn){ btn.disabled=true; btn.textContent=form.dataset.sending || (es ? 'Enviando…' : 'Sending…'); }
      try{
        var res = await fetch(form.action, { method:'POST', body:new FormData(form), headers:{'Accept':'application/json'} });
        if(res.ok){
          form.classList.add('sent');
          var done = form.parentElement.querySelector('.intake-done');
          if(done){ done.classList.add('show'); done.setAttribute('tabindex','-1'); done.focus({preventScroll:true}); done.scrollIntoView({behavior:'smooth',block:'center'}); }
        } else {
          var data = await res.json().catch(function(){ return {}; });
          var msg = (data.errors && data.errors.map(function(x){ return x.message; }).join(', ')) || errMsg;
          if(status){ status.className='form-status err'; status.textContent=msg; }
          if(btn){ btn.disabled=false; btn.textContent=label; }
        }
      }catch(err){
        if(status){ status.className='form-status err'; status.textContent=netMsg; }
        if(btn){ btn.disabled=false; btn.textContent=label; }
      }
    });
  });
})();
