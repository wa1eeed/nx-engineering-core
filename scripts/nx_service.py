"""Deterministic routing of owner requests. No model, network or permission grant."""
import re
import unicodedata

# Ordered by specificity and risk. Each match is visible in the brief; an
# unrecognized request is sent to planning rather than guessing a code change.
RULES = [
    ('government-integration', ('government', 'regulatory sandbox', 'هيئه', 'هيئة', 'حكوم', 'تشريعي', 'ربط حكومي', 'عدم ممانعة')),
    ('mcp', ('mcp', 'model context protocol', 'ربط الوكلاء')),
    ('security', ('security', 'cyber', 'penetration', 'vulnerability', 'ثغر', 'اختراق', 'سيبراني', 'صلاحيات', 'عزل العملاء', 'تسريب')),
    ('release', ('deploy', 'rollback', 'release', 'staging', 'production', 'نشر', 'استرجاع', 'ترقيه', 'ترقية', 'صيان')),
    ('database', ('database', 'schema migration', 'postgres', 'sql', 'قاعده البيانات', 'قاعدة البيانات', 'قواعد البيانات', 'ترحيل البيانات')),
    ('mobile', ('mobile', 'ios', 'android', 'جوال', 'موبايل', 'هواتف', 'تطبيق الجوال')),
    ('landing', ('landing page', 'marketing page', 'صفحة هبوط', 'صفحه هبوط', 'صفحة تسويقية')),
    ('office', ('virtual office', 'مكتب افتراضي', 'المكتب الافتراضي', 'غرفة العمليات', 'شاشة مركزي', 'مراقبة الخبراء', 'محاكاة الخبراء')),
    ('enterprise', ('ui/ux', 'ui ux', 'design', 'dashboard', 'admin hub', 'نسخ تصميم', 'تصميم', 'استنسخ', 'اقتبس', 'مكون', 'مكوّن', 'واجه', 'لوحه', 'لوحة', 'خط tajawal', 'الخطوط', 'ايقونات', 'أيقونات', 'جدول')),
    ('transaction', ('payment', 'invoice', 'refund', 'checkout', 'transaction', 'payout', 'quote', 'renewal', 'دفع', 'فاتورة', 'استرداد', 'تجديد', 'اصدار وثيقة', 'إصدار وثيقة', 'عمولة')),
    ('documentation', ('documentation', 'readme', 'changelog', 'openapi', 'postman', 'توثيق', 'دليل المطور', 'وثائق')),
    ('engineering', ('api', 'backend', 'frontend', 'bug', 'feature', 'endpoint', 'integrate', 'integration', 'integrating', 'تطوير', 'اصلاح', 'إصلاح', 'خلل', 'ميزة', 'خطأ', 'ربط', 'سورس')),
]


def normalize(text):
    text = unicodedata.normalize('NFKC', text).lower()
    text = ''.join(c for c in text if not unicodedata.combining(c))
    return text.translate(str.maketrans('أإآىة', 'ااايه'))


def classify(title, brief=''):
    raw = normalize(title + ' ' + brief)
    matches = []
    for flow, terms in RULES:
        found = []
        for term in terms:
            t = normalize(term)
            # Avoid matching "ios" inside unrelated ASCII words.
            ok = (re.search(r'(?<![a-z0-9])'+re.escape(t)+r'(?![a-z0-9])', raw)
                  if t.isascii() else t in raw)
            if ok:
                found.append(term)
        if found:
            matches.append({'flow': flow, 'signals': found[:4]})
    ambiguous = len(matches)>1 and bool(re.search(r'\b(?:do not|don.t|never|لا|عدم)\b',raw))
    return {'flow': matches[0]['flow'] if matches and not ambiguous else 'triage',
            'matches': matches, 'method': 'rules-v1',
            'needs_triage': not bool(matches) or ambiguous}


def combine_stages(primary, matches, flows):
    """Retain primary workflow and add specialist planning for secondary domains.
    Added experts review boundary requirements before implementation; they do not
    get blanket code-change authority.
    """
    stages = [list(s) for s in flows[primary]]
    additions = {
        'government-integration': ['government-integration-specialist','cybersecurity-engineer'],
        'mcp': ['mcp-architect','cybersecurity-engineer'],
        'security': ['cybersecurity-engineer'],
        'release': ['devops-engineer'],
        'database': ['database-engineer'],
        'mobile': ['mobile-ux','enterprise-ux','frontend-engineer','motion-designer'],
        'landing': ['landing-designer','enterprise-ux','frontend-engineer','motion-designer'],
        'office': ['enterprise-ux','frontend-engineer','motion-designer'],
        'enterprise': ['enterprise-ux','frontend-engineer','motion-designer','ui-ux-designer','design-system-engineer'],
        'transaction': ['software-architect','database-engineer'],
        'documentation': ['documentation-engineer'],
        'engineering': ['software-architect'],
    }
    known = {expert for stage in stages for expert in stage}
    expanded = []
    for match in matches:
        for expert in additions.get(match['flow'], []):
            if expert not in known:
                known.add(expert)
                expanded.append(expert)
    if expanded:
        stages.insert(1, expanded)
    return stages
