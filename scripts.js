// Small helpers for accessibility
document.addEventListener('DOMContentLoaded',function(){
  var year = document.getElementById('year');
  if(year) year.textContent = new Date().getFullYear();

  var form = document.getElementById('contact-form');
  if(form){
    form.addEventListener('submit',function(e){
      e.preventDefault();
      var status = document.getElementById('form-status');
      status.textContent = 'Sending…';
      // Basic client-side validation
      var name = form.name.value.trim();
      var email = form.email.value.trim();
      var message = form.message.value.trim();
      if(!name||!email||!message){
        status.textContent = 'Please fill all required fields.';
        return;
      }
      // Simulate async send
      setTimeout(function(){
        status.textContent = 'Message sent. Thank you!';
        form.reset();
      },700);
    });
  }
});
