/**
 * Indian Mobile Number Validator Client Library
 * Conforming to SadaHaq Microservice Registry Specification
 * Validates 10-digit Indian mobile numbers (DoT 6, 7, 8, 9 series)
 */

window.IndianMobileValidator = {
  allowedPrefixes: ['6', '7', '8', '9'],
  requiredLength: 10,

  clean: function(val) {
    if (!val) return '';
    let s = String(val).replace(/[\s\-\+]/g, '');
    if (s.startsWith('91') && s.length === 12) {
      s = s.substring(2);
    }
    return s;
  },

  validateSync: function(val) {
    const s = this.clean(val);
    if (!s) {
      return { valid: false, error: 'Mobile number cannot be empty.' };
    }
    if (!/^\d+$/.test(s)) {
      return { valid: false, error: 'Mobile number must contain digits only.' };
    }
    if (s.length !== this.requiredLength) {
      return { valid: false, error: 'Mobile number must be exactly 10 digits.' };
    }
    if (!this.allowedPrefixes.includes(s[0])) {
      return { valid: false, error: 'Mobile number must start with 6, 7, 8, or 9 (DoT Series).' };
    }
    return { valid: true, mobile: s, prefix: s[0], error: null };
  },

  validateAPI: async function(val) {
    const s = this.clean(val);
    try {
      const resp = await fetch('/api/v1/validate-mobile', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ mobile: s })
      });
      const data = await resp.json();
      return data;
    } catch (err) {
      return this.validateSync(s);
    }
  }
};
