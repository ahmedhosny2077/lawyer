const PHONE_COUNTRIES = [
  { code: '+965', flag: '🇰🇼', name: 'الكويت', digits: 8 },
  { code: '+966', flag: '🇸🇦', name: 'السعودية', digits: 9 },
  { code: '+971', flag: '🇦🇪', name: 'الإمارات', digits: 9 },
  { code: '+973', flag: '🇧🇭', name: 'البحرين', digits: 8 },
  { code: '+974', flag: '🇶🇦', name: 'قطر', digits: 8 },
  { code: '+968', flag: '🇴🇲', name: 'عمان', digits: 8 },
  { code: '+20',  flag: '🇪🇬', name: 'مصر', digits: 10 },
  { code: '+962', flag: '🇯🇴', name: 'الأردن', digits: 9 },
  { code: '+964', flag: '🇮🇶', name: 'العراق', digits: 10 },
  { code: '+961', flag: '🇱🇧', name: 'لبنان', digits: 8 },
  { code: '+212', flag: '🇲🇦', name: 'المغرب', digits: 9 },
  { code: '+216', flag: '🇹🇳', name: 'تونس', digits: 8 },
  { code: '+213', flag: '🇩🇿', name: 'الجزائر', digits: 9 },
  { code: '+90',  flag: '🇹🇷', name: 'تركيا', digits: 10 },
  { code: '+1',   flag: '🇺🇸', name: 'أمريكا', digits: 10 },
  { code: '+44',  flag: '🇬🇧', name: 'بريطانيا', digits: 10 },
  { code: '+91',  flag: '🇮🇳', name: 'الهند', digits: 10 },
  { code: '+92',  flag: '🇵🇰', name: 'باكستان', digits: 10 },
  { code: '+880', flag: '🇧🇩', name: 'بنغلاديش', digits: 10 },
  { code: '+63',  flag: '🇵🇭', name: 'الفلبين', digits: 10 },
  { code: '+94',  flag: '🇱🇰', name: 'سريلانكا', digits: 9 },
  { code: '+977', flag: '🇳🇵', name: 'نيبال', digits: 10 },
  { code: '+251', flag: '🇪🇹', name: 'إثيوبيا', digits: 9 },
  { code: '+249', flag: '🇸🇩', name: 'السودان', digits: 9 },
  { code: '+218', flag: '🇱🇾', name: 'ليبيا', digits: 9 },
  { code: '+967', flag: '🇾🇪', name: 'اليمن', digits: 9 },
  { code: '+963', flag: '🇸🇾', name: 'سوريا', digits: 9 },
  { code: '+970', flag: '🇵🇸', name: 'فلسطين', digits: 9 },
];

function phoneInput(fieldId, existingValue, defaultCode) {
  let initialCode = defaultCode || '+965';
  let initialNumber = '';

  if (existingValue) {
    const val = existingValue.replace(/\s+/g, '');
    if (val.startsWith('+')) {
      const matched = PHONE_COUNTRIES.find(c => val.startsWith(c.code));
      if (matched) {
        initialCode = matched.code;
        initialNumber = val.slice(matched.code.length);
      } else {
        initialNumber = val;
      }
    } else if (val.startsWith('00')) {
      const stripped = '+' + val.slice(2);
      const matched = PHONE_COUNTRIES.find(c => stripped.startsWith(c.code));
      if (matched) {
        initialCode = matched.code;
        initialNumber = stripped.slice(matched.code.length);
      } else {
        initialNumber = val;
      }
    } else {
      initialNumber = val;
    }
  }

  const initialCountry = PHONE_COUNTRIES.find(c => c.code === initialCode) || PHONE_COUNTRIES[0];

  return {
    open: false,
    search: '',
    selectedCode: initialCountry.code,
    selectedFlag: initialCountry.flag,
    selectedName: initialCountry.name,
    localNumber: initialNumber,
    countries: PHONE_COUNTRIES,

    get filteredCountries() {
      if (!this.search) return this.countries;
      const q = this.search.toLowerCase();
      return this.countries.filter(c =>
        c.name.includes(q) || c.code.includes(q)
      );
    },

    get fullNumber() {
      const num = this.localNumber.replace(/[^0-9]/g, '');
      if (!num) return '';
      return this.selectedCode + num;
    },

    selectCountry(c) {
      this.selectedCode = c.code;
      this.selectedFlag = c.flag;
      this.selectedName = c.name;
      this.open = false;
      this.search = '';
      this.updateHidden();
    },

    updateHidden() {
      this.localNumber = this.localNumber.replace(/[^0-9]/g, '');
    },
  };
}
