document.documentElement.className+=' js';
/* Inside Aiwa (or with ?strip) the page is a strip: it scrolls sideways, and a swipe up or down belongs to the application (it goes to the next profile). */
var aiwaStrip=document.querySelector('meta[name="aiwa-strip"]');
if(aiwaStrip&&(/AiwaApp/.test(navigator.userAgent)||/[?&]strip\b/.test(location.search)))document.documentElement.className+=(aiwaStrip.getAttribute('content')==='cols'?' hcols':' hstrip');