/*
  TRAVEL N MORE — site settings
  ------------------------------------------------------------
  Fill these in and every contact link, button and form on the
  site wires itself up. Anything left empty is hidden.

  formEndpoint: a form backend URL (Formspree, Getform, Basin…),
  e.g. "https://formspree.io/f/abcdwxyz". When set, enquiries and
  newsletter sign-ups are posted there. Without it, the enquiry form
  opens WhatsApp (if set) or an email draft (if set).
*/
window.TNM_CONFIG = {
  whatsapp: "",          // digits incl. country code, e.g. "919800000000"
  whatsappDisplay: "",   // shown on the page, e.g. "+91 98000 00000"
  phone: "",             // e.g. "+919800000000"
  phoneDisplay: "",
  email: "",             // e.g. "hello@yourdomain.com"
  address: "",           // optional studio address
  instagram: "",         // full URL
  facebook: "",          // full URL
  formEndpoint: ""
};
