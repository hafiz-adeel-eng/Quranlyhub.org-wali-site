# -*- coding: utf-8 -*-
"""Article content for quranlyhub.org /free-resources/ guides (Dec 2026).
Each article: slug, title, desc, h1, eyebrow, lead, perks, body (HTML sections), faq [(q, a)], related slugs.
Religious content is limited to well-established, standard rules (Hafs 'an 'Asim) and is stated plainly."""

AR = lambda t: f'<span lang="ar" dir="rtl" class="ar">{t}</span>'

# ---------------------------------------------------------------- Arabic alphabet table
LETTERS = [
    ('ا', 'alif', 'a / long aa', 'No sound of its own. It carries a vowel, or stretches a fatha into a long “aa”.', False),
    ('ب', 'baa', 'b', 'Lips close and open, like English b.', True),
    ('ت', 'taa', 't', 'Tongue tip touches the upper front teeth, a light t.', True),
    ('ث', 'thaa', 'th', 'Tongue tip between the teeth, like “th” in “think”.', True),
    ('ج', 'jeem', 'j', 'Middle of the tongue meets the roof of the mouth, like j in “jam”.', True),
    ('ح', 'Haa', 'h (deep)', 'A soft, breathy h from the middle of the throat. Not the English h.', True),
    ('خ', 'khaa', 'kh', 'Rough sound from the top of the throat, like “ch” in the Scottish “loch”.', True),
    ('د', 'daal', 'd', 'Tongue tip against the gum behind the upper teeth.', False),
    ('ذ', 'dhaal', 'dh', 'Tongue between the teeth, like “th” in “this”.', False),
    ('ر', 'raa', 'r', 'A quick roll of the tongue tip.', False),
    ('ز', 'zaay', 'z', 'Like English z.', False),
    ('س', 'seen', 's', 'Like English s.', True),
    ('ش', 'sheen', 'sh', 'Like “sh” in “ship”.', True),
    ('ص', 'Saad', 's (heavy)', 'A full, heavy s: the back of the tongue lifts and the mouth fills.', True),
    ('ض', 'Daad', 'd (heavy)', 'A heavy d from the side of the tongue. One of the hardest letters.', True),
    ('ط', 'Taa', 't (heavy)', 'A heavy t. The tongue lifts to the roof of the mouth.', True),
    ('ظ', 'Zaa', 'dh (heavy)', 'A heavy dh, with the tongue between the teeth.', True),
    ('ع', '‘ayn', '‘ (deep)', 'A squeezed sound from the middle of the throat. No English match.', True),
    ('غ', 'ghayn', 'gh', 'Like a gargle at the top of the throat, similar to the French r.', True),
    ('ف', 'faa', 'f', 'Top teeth touch the lower lip.', True),
    ('ق', 'qaaf', 'q', 'A deep k from the back of the tongue, far behind the English k.', True),
    ('ك', 'kaaf', 'k', 'The lighter k, further forward than qaaf.', True),
    ('ل', 'laam', 'l', 'Tongue tip on the upper gum.', True),
    ('م', 'meem', 'm', 'Lips together, like English m.', True),
    ('ن', 'noon', 'n', 'Tongue tip on the upper gum, sound through the nose.', True),
    ('ه', 'haa', 'h', 'The light English-style h from the bottom of the throat.', True),
    ('و', 'waaw', 'w / long oo', 'A w sound, or a long “oo” after a damma.', False),
    ('ي', 'yaa', 'y / long ee', 'A y sound, or a long “ee” after a kasra.', True),
]
ZWJ = '\u200d'


def letters_table():
    rows = ''
    for i, (ch, name, snd, tip, joins) in enumerate(LETTERS, 1):
        init = ch + ZWJ if joins else '—'
        med = ZWJ + ch + ZWJ if joins else '—'
        fin = ZWJ + ch
        rows += (f'<tr><th scope="row">{i}</th><td class="ar-cell" lang="ar" dir="rtl">{ch}</td><td>{name}</td><td>{snd}</td>'
                 f'<td class="ar-cell" lang="ar" dir="rtl">{init}</td><td class="ar-cell" lang="ar" dir="rtl">{med}</td><td class="ar-cell" lang="ar" dir="rtl">{fin}</td><td>{tip}</td></tr>')
    return ('<div class="table-wrap"><table class="ar-table"><caption class="pt-sr">The 28 Arabic letters with name, sound and joined forms</caption>'
            '<thead><tr><th scope="col">#</th><th scope="col">Letter</th><th scope="col">Name</th><th scope="col">Sound</th><th scope="col">Start</th><th scope="col">Middle</th><th scope="col">End</th><th scope="col">How it sounds</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div>')


def S(i, title, body, tint=False, label=None):
    lab = f'<p class="section-label">{label}</p>\n      ' if label else ''
    return (f'<section class="section{" section-tint" if tint else ""}" aria-labelledby="h-{i}">\n    <div class="container narrow">\n      {lab}<h2 id="h-{i}">{title}</h2>\n'
            f'{body}\n    </div>\n  </section>\n')


def ex(arabic, translit, note):
    return f'<li>{AR(arabic)} <em>({translit})</em>: {note}</li>'


ARTICLES = []

# ================================================================= 1. TAJWEED RULES
ARTICLES.append(dict(
    slug='tajweed-rules',
    date='2026-12-22',
    title='Tajweed Rules for Beginners: What Is Tajweed?',
    desc='What tajweed means and the main tajweed rules for beginners: makharij, noon sakinah, meem sakinah, ghunnah, madd, qalqalah and stopping. Free guide.',
    h1='Tajweed Rules for Beginners: What Is Tajweed?',
    eyebrow='Free guide &middot; Tajweed',
    lead='Tajweed is the set of rules for reciting the Quran with each letter pronounced correctly. This guide explains what tajweed is, the main rules in the order a beginner should learn them, and the mistakes teachers hear most often.',
    perks=['Main rules in learning order', 'Simple examples', 'Mistakes to avoid'],
    sections=lambda: [
        S('what', 'What Is Tajweed?', f'''      <p>Tajweed comes from an Arabic word that means to make something excellent. In Quran recitation it means giving every letter its due: pronouncing it from the right place in the mouth or throat, with the right qualities, and holding or shortening each sound for the right length. The Quran asks for this kind of careful reading: {AR('وَرَتِّلِ الْقُرْآنَ تَرْتِيلًا')} <em>“and recite the Quran with measured recitation”</em> (Quran 73:4).</p>
      <p>The rules are not new inventions to make reading harder. They describe how the Quran has been recited, passed from teacher to student, from the time of the Prophet &#65018; until today. The recitation most commonly taught around the world, and the one this guide follows, is Hafs from &lsquo;Asim.</p>
      <p>Tajweed is also about meaning. Some letters sound close to each other, such as {AR('ت')} and {AR('ط')}, or {AR('س')} and {AR('ص')}. Swapping one for the other can turn a word into a different word. Learning tajweed is how a reader learns to hear and avoid that.</p>''', label='The basics'),
        S('order', 'The Tajweed Rules in the Order to Learn Them', '''      <p>A beginner does not need all the rules on day one. This is the order most teachers follow, and the order that works best for kids and adults alike.</p>
      <ol>
        <li><strong>Letters and their sounds.</strong> Before any rule, you must be able to say each of the 28 letters correctly. Start with the <a href="/free-resources/arabic-alphabet-for-quran-readers/">Arabic alphabet for Quran readers</a> or the <a href="/free-resources/noorani-qaida/">Noorani Qaida reader</a>.</li>
        <li><strong>Makharij</strong> (the places the letters come from).</li>
        <li><strong>Sifat</strong> (the qualities of each letter, such as heavy or light).</li>
        <li><strong>Noon sakinah and tanween</strong>, then <strong>meem sakinah</strong>.</li>
        <li><strong>Ghunnah</strong> (the nasal sound).</li>
        <li><strong>Madd</strong> (stretching a vowel) and <strong>qalqalah</strong> (the echo on five letters).</li>
        <li><strong>Heavy and light letters</strong>, including how to say the letter raa and the name of Allah.</li>
        <li><strong>Waqf and ibtida</strong> (where to stop and how to start again).</li>
      </ol>''', tint=True, label='A learning path'),
        S('makharij', '1. Makharij: Where Each Letter Comes From', '''      <p>Makharij is the plural of makhraj, the exit point of a sound. The letters come from five general areas, and within them from about seventeen exact points.</p>
      <ul>
        <li><strong>The open space of the mouth and throat (al-jawf).</strong> The three long vowels: alif after a fatha, waaw after a damma, yaa after a kasra.</li>
        <li><strong>The throat (al-halq).</strong> Six letters, from the bottom of the throat to the top: hamza and haa, then &lsquo;ayn and Haa, then ghayn and khaa.</li>
        <li><strong>The tongue (al-lisan).</strong> Eighteen letters, from the back of the tongue to its tip, including qaaf, kaaf, jeem, the heavy letters and the letters made with the tip.</li>
        <li><strong>The lips (ash-shafatan).</strong> Faa, baa, meem and waaw.</li>
        <li><strong>The nasal passage (al-khayshum).</strong> The sound of ghunnah.</li>
      </ul>
      <p>The best way to learn a makhraj is to hear a teacher say the letter and then say it back. A book can show the place; it cannot tell you whether your sound is right. The full chart of all 17 points is in <a href="/free-resources/makharij-al-huroof/">Makharij al Huroof</a>.</p>''', label='Rule 1'),
        S('sifat', '2. Sifat: The Qualities of a Letter', '''      <p>Two letters can come from the same place and still sound different, because of their qualities (sifat). The one a beginner meets first is <strong>heavy and light</strong>. Seven letters are always heavy (tafkheem): khaa, Saad, Daad, Taa, Zaa, ghayn and qaaf. Heavy letters are said with the back of the tongue lifted, so the mouth fills with the sound. The rest are light (tarqeeq). The pairs {s} are the classic test: if your light and heavy versions sound the same, that is the first thing to practise.</p>'''.replace('{s}', 'seen/Saad, taa/Taa and dhaal/Zaa')),
        S('noon', '3. Noon Sakinah and Tanween', '''      <p>A noon with a sukoon, or the “un / an / in” ending called tanween, is read in one of four ways depending on the letter that comes after it: <em>izhar</em> (clear), <em>idgham</em> (merging), <em>iqlab</em> (changing) or <em>ikhfa</em> (hiding). This is the rule that appears most often in the Quran, so it is worth learning well. The full rules, letters and examples are in <a href="/free-resources/noon-sakinah-and-tanween-rules/">Noon Sakinah and Tanween Rules</a>.</p>''', tint=True, label='Rule 3'),
        S('meem', '4. Meem Sakinah', f'''      <p>A meem with a sukoon has three rules, depending on the next letter.</p>
      <ul>
        <li><strong>Idgham shafawi.</strong> Followed by another meem: the two merge into one meem with ghunnah, as in {AR('لَهُم مَّا')}.</li>
        <li><strong>Ikhfa shafawi.</strong> Followed by baa: the meem is held lightly on the lips with ghunnah, as in {AR('تَرْمِيهِم بِحِجَارَةٍ')}.</li>
        <li><strong>Izhar shafawi.</strong> Followed by any other letter: the meem is said clearly, with the lips closing fully. Take extra care before waaw and faa, so the meem is not hidden.</li>
      </ul>
      <p>Letters, examples and common mistakes are in the full guide: <a href="/free-resources/meem-sakinah-rules/">Meem Sakinah Rules</a>.</p>''', label='Rule 4'),
        S('ghunnah', '5. Ghunnah', f'''      <p>Ghunnah is the nasal sound that comes through the nose. It belongs to noon and meem, and it is strongest when either one carries a shaddah, as in {AR('إِنَّ')} and {AR('ثُمَّ')}. Hold it for about two counts. A count is the time it takes to fold one finger at an even pace.</p>''', tint=True, label='Rule 5'),
        S('madd', '6. Madd and Qalqalah', '''      <p>Madd is stretching a long vowel, and qalqalah is a light echo on five letters. Both are common in short surahs, so beginners meet them early. See <a href="/free-resources/qalqalah-and-madd-rules/">Qalqalah and Madd Rules</a> for the letters, the counts and examples.</p>''', label='Rule 6'),
        S('waqf', '7. Waqf: Where to Stop', '''      <p>When you stop at the end of a verse or a word, the last vowel is dropped and the word ends on a sukoon, so a word that ends in a damma or kasra is stopped on the bare letter. A word ending in fathatan is stopped with a long “aa” instead. A word ending with the round taa, {t}, becomes a haa when you stop. Teachers also mark places where you should stop or not stop, because stopping in the wrong place can break the sense of a verse. The marks in the Madinah mushaf and in most printed copies show where to stop.</p>'''.replace('{t}', AR('ة'))),
        S('mistakes', 'Common Tajweed Mistakes Beginners Make', '''      <ul>
        <li>Saying every letter in the throat and not telling the heavy and light letters apart.</li>
        <li>Reading too fast, so the madd and ghunnah shrink away.</li>
        <li>Stretching short vowels without noticing.</li>
        <li>Turning qaaf into kaaf, or Haa into haa.</li>
        <li>Learning the names of the rules but never saying them aloud to a teacher.</li>
      </ul>
      <p>Most of these are heard, not read. That is why tajweed is taught one to one: a teacher hears what you really say and corrects it in the moment, a thing a book, a video or a group class rarely does.</p>''', tint=True),
        S('learn', 'How to Learn Tajweed', '''      <p>Read a little every day, but say it out loud. Learn one rule, find it in the Quran, and read ten examples before you move on. Keep a notebook of the verses where you stumbled. When you can read the Arabic letters and short words smoothly, a <a href="/courses/quran-reading-tajweed/">Quran reading with Tajweed course</a> with a teacher takes you through the mushaf with all these rules applied. If you are still learning the letters, start with the <a href="/courses/noorani-qaida/">Noorani Qaida course</a>.</p>'''),
    ],
    faq=[
        ('What is tajweed in simple words?', 'Tajweed is the set of rules for reciting the Quran correctly: saying each letter from its proper place, with its proper qualities, and holding or shortening sounds for the right length.'),
        ('What are the main tajweed rules?', 'The main rules for a beginner are makharij (where letters come from), noon sakinah and tanween, meem sakinah, ghunnah, madd, qalqalah, heavy and light letters, and waqf (stopping). They are best learned in that order.'),
        ('Can I learn tajweed without a teacher?', 'A book or video can teach the rules, but only a teacher can hear your mistakes and correct them. Most people learn the theory alone and the pronunciation with a teacher.'),
        ('How long does it take to learn tajweed?', 'It depends on the student, the daily practice and how well they read Arabic already. A reader who can already read the Quran slowly can learn the main rules over several months with regular lessons. There is no fixed time.'),
        ('Is tajweed the same as reading the Quran?', 'No. Reading the Quran means being able to read the Arabic text. Tajweed is how you read it correctly, with the right sounds and lengths.'),
    ],
    related=['noon-sakinah-and-tanween-rules', 'qalqalah-and-madd-rules', 'arabic-alphabet-for-quran-readers'],
))

# ================================================================= 2. NOON SAKINAH
ARTICLES.append(dict(
    slug='noon-sakinah-and-tanween-rules',
    date='2026-12-22',
    title='Noon Sakinah and Tanween Rules: Idgham, Ikhfa',
    desc='The four noon sakinah and tanween rules in tajweed: izhar, idgham, iqlab and ikhfa, with the letters, simple memory aids and Quran examples. Free guide.',
    h1='Noon Sakinah and Tanween Rules: Izhar, Idgham, Iqlab and Ikhfa',
    eyebrow='Free guide &middot; Tajweed',
    lead='When a noon has a sukoon, or a word ends in tanween, the sound changes depending on the letter that follows. There are four rules: izhar, idgham, iqlab and ikhfa. This page gives the letters, the memory aids and an example for each.',
    perks=['4 rules, all letters', 'Quran examples', 'Memory aids'],
    sections=lambda: [
        S('what', 'What Are Noon Sakinah and Tanween?', f'''      <p><strong>Noon sakinah</strong> is a noon with a sukoon, as in {AR('مِنْ')}. <strong>Tanween</strong> is the double vowel at the end of a word, as in {AR('كِتَابٌ')}, {AR('كِتَابًا')} and {AR('كِتَابٍ')}. Tanween is pronounced as a noon sound (“un”, “an”, “in”), so it follows the same rules as noon sakinah.</p>
      <p>The rule you use depends only on the <strong>next letter</strong>, the one that comes right after the noon or the tanween. The Arabic letters fall into four groups, and each group has its own rule.</p>
      <div class="table-wrap"><table><caption class="pt-sr">The four rules and their letters</caption>
      <thead><tr><th scope="col">Rule</th><th scope="col">Meaning</th><th scope="col">Next letter</th><th scope="col">Number</th></tr></thead>
      <tbody>
      <tr><th scope="row">Izhar</th><td>Say the noon clearly</td><td lang="ar" dir="rtl" class="ar-cell">ء ه ع ح غ خ</td><td>6 letters</td></tr>
      <tr><th scope="row">Idgham</th><td>Merge the noon into the next letter</td><td lang="ar" dir="rtl" class="ar-cell">ي ر م ل و ن</td><td>6 letters</td></tr>
      <tr><th scope="row">Iqlab</th><td>Change the noon into a meem sound</td><td lang="ar" dir="rtl" class="ar-cell">ب</td><td>1 letter</td></tr>
      <tr><th scope="row">Ikhfa</th><td>Hide the noon, with ghunnah</td><td lang="ar" dir="rtl" class="ar-cell">ت ث ج د ذ ز س ش ص ض ط ظ ف ق ك</td><td>15 letters</td></tr>
      </tbody></table></div>
      <p class="table-note">6 + 6 + 1 + 15 = 28, so every Arabic letter belongs to exactly one rule.</p>''', label='The basics'),
        S('izhar', '1. Izhar: Say the Noon Clearly', f'''      <p>Izhar means clear. When the next letter is one of the six throat letters, the noon comes out plainly, with no merging and no extra nasal sound. These letters come from the throat, far from where the noon is made, so the two sounds cannot blend.</p>
      <p><strong>Memory aid:</strong> the letters are the six letters of the throat: hamza, haa, &lsquo;ayn, Haa, ghayn, khaa.</p>
      <ul>
        {ex('مَنْ آمَنَ', 'man aamana', 'noon, then hamza')}
        {ex('عَلِيمٌ حَكِيمٌ', 'aleemun hakeem', 'tanween, then Haa. Say “un” clearly before “hakeem”.')}
        {ex('مِنْ خَيْرٍ', 'min khayrin', 'noon, then khaa')}
      </ul>''', tint=True, label='Rule 1'),
        S('idgham', '2. Idgham: Merge the Noon', f'''      <p>Idgham means merging. The noon is blended into the next letter, so you say the next letter with a shaddah. There are two kinds, depending on the letter.</p>
      <h3>Idgham with ghunnah: ي ن م و</h3>
      <p>For four letters the merge keeps the nasal sound, about two counts. <strong>Memory aid:</strong> the word <em>yanmu</em> (<span lang="ar" dir="rtl" class="ar">ينمو</span>) holds the four letters: yaa, noon, meem, waaw.</p>
      <ul>
        {ex('مَنْ يَقُولُ', 'man yaqoolu', 'noon merges into yaa, with ghunnah')}
        {ex('مِن وَلِيٍّ', 'miw waliyyin', 'noon merges into waaw, with ghunnah')}
      </ul>
      <h3>Idgham without ghunnah: ل ر</h3>
      <p>For laam and raa the noon disappears completely, with no nasal sound.</p>
      <ul>
        {ex('مِن رَّبِّهِمْ', 'mir rabbihim', 'noon merges into raa, no ghunnah')}
        {ex('غَفُورٌ رَّحِيمٌ', 'ghafoorur raheem', 'tanween merges into raa, no ghunnah')}
      </ul>
      <p><strong>One condition:</strong> idgham only happens when the noon and the next letter are in <em>different words</em>. If they are in the same word, the noon is said clearly. There are four such words in the Quran: {AR('الدُّنْيَا')}, {AR('بُنْيَانٌ')}, {AR('صِنْوَانٌ')} and {AR('قِنْوَانٌ')}. Students memorise these four words so they do not merge the noon by mistake.</p>''', label='Rule 2'),
        S('iqlab', '3. Iqlab: Change the Noon to Meem', f'''      <p>Iqlab means turning over. There is only one letter for this rule: baa. The noon or tanween is changed into a meem sound, held for about two counts with ghunnah, and the lips stay lightly closed before the baa.</p>
      <ul>
        {ex('مِن بَعْدِ', 'mim ba‘di', 'the noon is said as a meem')}
        {ex('سَمِيعًا بَصِيرًا', 'samee‘am baseera', 'tanween becomes a meem sound before baa')}
      </ul>
      <p>Many beginners say a plain noon here, or close the lips too hard. The lips only touch lightly, and the sound rings through the nose.</p>''', tint=True, label='Rule 3'),
        S('ikhfa', '4. Ikhfa: Hide the Noon', f'''      <p>Ikhfa means hiding. For the remaining fifteen letters, the noon is not said clearly and not merged. It is held halfway, between izhar and idgham, with ghunnah of about two counts, and the tongue is placed ready for the next letter without touching the roof of the mouth.</p>
      <p><strong>The fifteen letters:</strong> <span lang="ar" dir="rtl" class="ar">ت ث ج د ذ ز س ش ص ض ط ظ ف ق ك</span>. Teachers use a short poem to remember them: <em>sif dhaa thanaa kam jaada shakhsun qad samaa, dum tayyiban zid fee tuqaa, da&lsquo; zaalimaa</em>. The first letter of each word is one of the fifteen. A simpler way is to learn this rule last: if the next letter is not in izhar, idgham or iqlab, the rule is ikhfa.</p>
      <ul>
        {ex('أَنتُمْ', 'antum', 'noon, then taa')}
        {ex('رَسُولٌ كَرِيمٌ', 'rasoolun kareem', 'tanween, then kaaf')}
        {ex('مِن قَبْلُ', 'min qablu', 'noon, then qaaf (a heavy letter, so the hidden noon is also heavy)')}
      </ul>
      <p>With heavy letters, the hidden noon takes a heavier sound; with light letters it stays light.</p>''', label='Rule 4'),
        S('quick', 'A Quick Way to Decide the Rule', '''      <ol>
        <li>Find the noon sakinah or tanween.</li>
        <li>Look at the next letter, even if it is in the next word.</li>
        <li>Throat letter? <strong>Izhar</strong>. Baa? <strong>Iqlab</strong>. One of <em>yanmu</em>? <strong>Idgham with ghunnah</strong>. Laam or raa? <strong>Idgham without ghunnah</strong>. Anything else? <strong>Ikhfa</strong>.</li>
      </ol>
      <p>Practise this on one page of Juz Amma every day, then say each example aloud. Rules that you read with your eyes only are forgotten in a week; rules that you say aloud with a teacher listening stay.</p>''', tint=True),
        S('next', 'What to Learn Next', '''      <p>After noon sakinah and tanween, learn the <a href="/free-resources/meem-sakinah-rules/">rules of meem sakinah and ghunnah</a>, then <a href="/free-resources/qalqalah-and-madd-rules/">qalqalah and madd</a>. The full list of rules in the order to learn them is in <a href="/free-resources/tajweed-rules/">Tajweed Rules for Beginners</a>. If you want a teacher to listen to you and correct you, <a href="/courses/quran-reading-tajweed/">Quran reading with Tajweed</a> is taught one to one.</p>'''),
    ],
    faq=[
        ('What are the four rules of noon sakinah and tanween?', 'Izhar (clear), idgham (merging), iqlab (changing to a meem sound) and ikhfa (hiding). Which one applies depends on the letter that comes after the noon or the tanween.'),
        ('How many letters are there for each rule?', 'Izhar has six letters, idgham has six, iqlab has one (baa) and ikhfa has fifteen. Together they cover all 28 Arabic letters.'),
        ('What is the difference between idgham and ikhfa?', 'In idgham the noon is merged into the next letter, so it disappears. In ikhfa the noon is hidden but kept, as a nasal sound held halfway, before the next letter.'),
        ('Why is there no idgham in the word dunya?', 'Idgham with the noon only happens between two words. When the noon and the next letter are inside one word, as in dunya, bunyan, sinwan and qinwan, the noon is said clearly.'),
        ('How long is ghunnah held?', 'About two counts, where a count is the time of folding a finger at an even pace.'),
    ],
    related=['tajweed-rules', 'qalqalah-and-madd-rules', 'how-to-learn-quran-online'],
))

# ================================================================= 3. QALQALAH + MADD
ARTICLES.append(dict(
    slug='qalqalah-and-madd-rules',
    title='Qalqalah and Madd Rules in Tajweed, Explained',
    desc='Qalqalah and madd rules in tajweed: the five qalqalah letters, the types of madd and how many counts each takes, with simple Quran examples. Free guide.',
    h1='Qalqalah and Madd Rules in Tajweed',
    eyebrow='Free guide &middot; Tajweed',
    lead='Qalqalah is a small echo on five letters. Madd is the stretching of a long vowel for a set number of counts. Both appear in the shortest surahs, so a beginner meets them in the first week of reading.',
    perks=['5 qalqalah letters', 'Madd types with counts', 'Examples from short surahs'],
    sections=lambda: [
        S('qal', 'Qalqalah: The Echo on Five Letters', f'''      <p>Qalqalah means shaking or vibration. Five letters have it: {AR('ق ط ب ج د')}. <strong>Memory aid:</strong> the phrase <em>qutbu jadin</em> ({AR('قُطْبُ جَدٍّ')}) holds all five.</p>
      <p>The echo happens when one of these letters has a sukoon, or when you stop on it. The sound is a light bounce, not an extra vowel and not a new letter. If it becomes a full “a” or “uh”, it has gone too far. If there is no bounce at all, the letter sounds dull.</p>
      <h3>Degrees of qalqalah</h3>
      <ul>
        <li><strong>Sughra (small):</strong> the letter has a sukoon in the middle of a word. A light bounce. Example: {AR('اقْرَأْ')} (<em>iqra</em>) and {AR('يَجْعَلُونَ')} (<em>yaj&lsquo;aloon</em>).</li>
        <li><strong>Kubra (large):</strong> you stop on the letter at the end of a word or verse. This is the strongest bounce, especially when the letter also has a shaddah. Example: {AR('الْفَلَقِ')} (<em>al-falaq</em>) and {AR('أَحَدٌ')} (<em>ahad</em>) when you stop.</li>
      </ul>
      <p>Surah Al-Ikhlas and Surah Al-Falaq are good practice for qalqalah because both end verses with these letters.</p>''', label='Qalqalah'),
        S('madd', 'Madd: Stretching the Vowel', f'''      <p>Madd means to extend. It is the lengthening of a vowel sound, measured in <strong>counts</strong>, where one count is about the time it takes to fold one finger. The three <strong>madd letters</strong> are:</p>
      <ul>
        <li>{AR('ا')} alif, after a letter with a fatha</li>
        <li>{AR('و')} waaw with a sukoon, after a letter with a damma</li>
        <li>{AR('ي')} yaa with a sukoon, after a letter with a kasra</li>
      </ul>
      <p>Together they give the natural long vowels, as in {AR('قَالَ')}, {AR('يَقُولُ')} and {AR('قِيلَ')}.</p>''', tint=True, label='Madd'),
        S('types', 'The Types of Madd and Their Counts', f'''      <p>The counts below follow the recitation of Hafs from &lsquo;Asim, the one most commonly taught.</p>
      <div class="table-wrap"><table><caption class="pt-sr">Types of madd, when they occur and how many counts</caption>
      <thead><tr><th scope="col">Type</th><th scope="col">When it happens</th><th scope="col">Counts</th><th scope="col">Example</th></tr></thead>
      <tbody>
      <tr><th scope="row">Madd tabee&lsquo;i (natural)</th><td>A madd letter with nothing after it that forces a longer stretch</td><td>2</td><td>{AR('قَالَ')}</td></tr>
      <tr><th scope="row">Madd muttasil (joined)</th><td>A madd letter followed by hamza in the same word</td><td>4 or 5</td><td>{AR('جَاءَ')}, {AR('السَّمَاءِ')}</td></tr>
      <tr><th scope="row">Madd munfasil (separated)</th><td>A madd letter at the end of a word, then hamza at the start of the next word</td><td>4 or 5 (some teachers also allow 2)</td><td>{AR('بِمَا أُنزِلَ')}</td></tr>
      <tr><th scope="row">Madd laazim (obligatory)</th><td>A madd letter followed by a letter with a fixed sukoon or a shaddah</td><td>6</td><td>{AR('الضَّالِّينَ')}</td></tr>
      <tr><th scope="row">Madd &lsquo;aarid lis-sukoon</th><td>A madd letter before the last letter of a word, when you stop on it</td><td>2, 4 or 6</td><td>{AR('نَسْتَعِينُ')} when stopping</td></tr>
      </tbody></table></div>
      <p class="table-note">The teacher you read with decides between the permitted counts, and teachers differ on munfasil. The point is to choose one length and keep it the same through the whole recitation.</p>''', label='Types of madd'),
        S('tips', 'How to Practise Madd and Qalqalah', '''      <ol>
        <li>Pick a short surah you already know, such as Al-Falaq or Al-Fil.</li>
        <li>Mark every madd letter with one colour and every qalqalah letter with another. Say what each one is aloud.</li>
        <li>Count with your fingers at the same pace each time. The natural madd is two counts, no more and no less.</li>
        <li>Record yourself, then listen for the places where the counts are uneven.</li>
        <li>Ask a teacher to listen. Uneven counts and weak qalqalah are hard to hear in your own voice.</li>
      </ol>''', tint=True),
        S('mistakes', 'Mistakes to Avoid', '''      <ul>
        <li>Making the natural madd too short, so “qaala” becomes “qala”.</li>
        <li>Making it too long, which turns it into a different madd.</li>
        <li>Adding a vowel after the qalqalah letter, so “ahad” becomes “ahadu”.</li>
        <li>Forgetting the echo when a verse ends on a qalqalah letter.</li>
      </ul>
      <p>The full list of rules is in <a href="/free-resources/tajweed-rules/">Tajweed Rules for Beginners</a>, and the noon rules are in <a href="/free-resources/noon-sakinah-and-tanween-rules/">Noon Sakinah and Tanween Rules</a>. For a teacher who listens and corrects, see <a href="/courses/quran-reading-tajweed/">Quran reading with Tajweed</a>.</p>'''),
    ],
    faq=[
        ('What are the qalqalah letters?', 'Five letters: qaaf, Taa, baa, jeem and daal, remembered with the phrase “qutbu jad”.'),
        ('What is the difference between qalqalah sughra and kubra?', 'Sughra is the light echo on a qalqalah letter with a sukoon in the middle of a word. Kubra is the stronger echo when you stop on the letter at the end of a word or verse.'),
        ('How many counts is natural madd?', 'Two counts. A count is about the time it takes to fold one finger at an even pace.'),
        ('Which madd is the longest?', 'Madd laazim, which is held for six counts. Madd muttasil is held for four or five.'),
        ('Is qalqalah the same as adding a vowel?', 'No. Qalqalah is a light bounce of the sound. If you hear a clear “a” or “u” after the letter, the echo is too heavy.'),
    ],
    related=['tajweed-rules', 'noon-sakinah-and-tanween-rules', 'arabic-alphabet-for-quran-readers'],
))

# ================================================================= 4. ARABIC ALPHABET
ARTICLES.append(dict(
    slug='arabic-alphabet-for-quran-readers',
    title='Arabic Alphabet Chart: 28 Letters with Sounds',
    desc='The Arabic alphabet for Quran readers: all 28 letters with names, sounds, how they join, harakat and the five areas of pronunciation. Free chart and guide.',
    h1='The Arabic Alphabet: 28 Letters for Quran Readers',
    eyebrow='Free chart &middot; Alif Baa Taa',
    lead='The Arabic alphabet has 28 letters, and it is written from right to left. This chart gives the name, sound and joined shapes of every letter, and explains the short vowels so you can start to read the Quran.',
    perks=['All 28 letters', 'Start, middle and end forms', 'Sound tips for each letter'],
    sections=lambda: [
        S('intro', 'The Arabic Alphabet at a Glance', f'''      <p>Arabic has 28 letters, all consonants. It is written and read from right to left. The letters are often taught in the order alif, baa, taa, thaa, and so on, which is why the alphabet is called <em>Alif Baa Taa</em>. Most letters join to the letter after them, so each letter has up to four shapes: alone, at the start of a joined group, in the middle and at the end.</p>
      <p>Hamza ({AR('ء')}) is usually written on or under alif, waaw or yaa, or on its own. Some teachers count it as a 29th letter; in the Quran it is an essential sound, so every reader learns it with the alphabet.</p>''', label='The basics'),
        S('chart', 'The 28 Letters: Names, Sounds and Shapes', letters_table() + '''
      <p class="table-note">Six letters (alif, daal, dhaal, raa, zaay, waaw) join to the letter before them but never to the letter after them. That is why they have no start or middle form. Shapes are shown in the Naskh style, as in most printed Qurans.</p>''', tint=True, label='The chart'),
        S('vowels', 'Short Vowels and Other Marks (Harakat)', f'''      <p>The Quran is written with small marks above and below the letters, which tell you how to say them. These marks are called <em>harakat</em>.</p>
      <ul>
        <li><strong>Fatha</strong> ({AR('بَ')}): a small line above the letter. Sound: “a”.</li>
        <li><strong>Kasra</strong> ({AR('بِ')}): a small line below the letter. Sound: “i”.</li>
        <li><strong>Damma</strong> ({AR('بُ')}): a small loop above. Sound: “u”.</li>
        <li><strong>Sukoon</strong> ({AR('بْ')}): a small circle. No vowel: the letter closes the syllable.</li>
        <li><strong>Shaddah</strong> ({AR('بّ')}): doubles the letter.</li>
        <li><strong>Tanween</strong> ({AR('بً بٍ بٌ')}): a doubled mark that adds an “n” sound at the end of a word.</li>
      </ul>
      <p>With the letters and these marks you can read any vocalised Arabic word, including every word of the Quran. The long vowels come from alif, waaw and yaa after the matching short vowel.</p>''', label='Reading'),
        S('makharij', 'Where the Letters Come From', '''      <p>Many beginners find that some Arabic letters have no English match. They come from five areas: the open space of the mouth, the throat, the tongue, the lips and the nose. Six letters are made in the throat: hamza, haa, &lsquo;ayn, Haa, ghayn and khaa. Four are made with the lips: faa, baa, meem and waaw. The other eighteen are made with the tongue. This is a map to start with; the 17 exact points are in <a href="/free-resources/makharij-al-huroof/">Makharij al Huroof</a>.</p>''', tint=True),
        S('similar', 'Letters That Look or Sound Alike', f'''      <p>These pairs cause most mistakes for beginners.</p>
      <ul>
        <li><strong>Look alike:</strong> baa, taa and thaa differ only in the dots. Jeem, Haa and khaa share one shape. Daal and dhaal, and raa and zaay, also differ only by a dot.</li>
        <li><strong>Sound alike:</strong> {AR('ت')} and {AR('ط')}, {AR('س')} and {AR('ص')}, {AR('د')} and {AR('ض')}, {AR('ذ')} and {AR('ظ')}, {AR('ه')} and {AR('ح')}, {AR('ك')} and {AR('ق')}. The first of each pair is light and the second is heavy or deeper.</li>
      </ul>
      <p>A child of four can learn these with a patient teacher, and an adult can learn them in the same way: by hearing the teacher say the letter and then saying it back.</p>''', label='Careful pairs'),
        S('learn', 'How to Learn the Letters', '''      <ol>
        <li>Learn four or five letters a day, saying the name and the sound each time.</li>
        <li>Write each letter in all of its shapes, from right to left.</li>
        <li>Add the three short vowels: read each letter as “ba, bi, bu”, then the next.</li>
        <li>Join two letters into a short word, then read it.</li>
        <li>Move on to the Noorani Qaida, which builds from single letters to whole verses.</li>
      </ol>
      <p>The <a href="/free-resources/noorani-qaida/">Noorani Qaida reader</a> on this site lets you tap any letter or word to hear it. If you would rather learn with a teacher, the <a href="/courses/noorani-qaida/">Noorani Qaida course</a> is taught one to one, for kids from age 4 and for adults starting from zero.</p>''', tint=True),
    ],
    faq=[
        ('How many letters are in the Arabic alphabet?', 'There are 28 letters. Hamza is often learned together with them and sometimes counted as a 29th.'),
        ('Which direction is Arabic written?', 'From right to left. Numbers are written left to right.'),
        ('What is Alif Baa Taa?', 'It is another name for the Arabic alphabet, taken from its first three letters, alif, baa and taa.'),
        ('Why do Arabic letters change shape?', 'Most letters join to the next one, so each letter has up to four shapes: alone, at the start, in the middle and at the end of a joined group.'),
        ('Can adults learn the Arabic alphabet from zero?', 'Yes. Adults and new Muslims start from the same letters as children, usually with the Noorani Qaida, and move at their own pace.'),
    ],
    related=['tajweed-rules', 'how-to-learn-quran-online', 'qalqalah-and-madd-rules'],
))

# ================================================================= 5. HOW TO LEARN QURAN ONLINE
ARTICLES.append(dict(
    slug='how-to-learn-quran-online',
    title='How to Learn Quran Online: A Beginner’s Guide',
    desc='How to learn the Quran online: the path from Arabic letters to Tajweed, what to look for in a teacher, red flags, costs and how to get started. Free guide.',
    h1='How to Learn Quran Online: A Practical Guide for Beginners',
    eyebrow='Free guide &middot; Learn Quran online',
    lead='Learning the Quran online works when you follow the right path and choose the right teacher. This guide explains the steps, what to check before you book, and the warning signs to look out for.',
    perks=['Step-by-step path', 'Teacher checklist', 'Red flags to avoid'],
    sections=lambda: [
        S('path', 'The Path: What You Learn, in Order', '''      <p>Almost everyone who learns to read the Quran follows the same road, whether a child of five or an adult of fifty.</p>
      <ol>
        <li><strong>Arabic letters.</strong> Learn to recognise and say the 28 letters. See the <a href="/free-resources/arabic-alphabet-for-quran-readers/">Arabic alphabet chart</a>.</li>
        <li><strong>Noorani Qaida.</strong> Join the letters into words, learn the short and long vowels, tanween and sukoon. The <a href="/free-resources/noorani-qaida/">Qaida reader</a> is free.</li>
        <li><strong>Reading the Quran.</strong> Move to the mushaf and read page by page with a teacher.</li>
        <li><strong>Tajweed.</strong> Learn the rules so you recite correctly. Start with <a href="/free-resources/tajweed-rules/">Tajweed Rules for Beginners</a>.</li>
        <li><strong>Meaning.</strong> Study translation and Tafseer, so you understand what you recite.</li>
        <li><strong>Memorisation (optional).</strong> Hifz starts with short surahs and builds up. See <a href="/free-resources/how-to-memorize-quran-at-home/">how to memorise the Quran at home</a>.</li>
      </ol>
      <p>Skipping a step is the most common reason learners get stuck. A student who rushes to the mushaf without the Qaida often reads with the same mistakes for years.</p>''', label='Step by step'),
        S('why', 'Why Learn Online?', '''      <p>An online class removes travel, so lessons fit around school, work and family. It also gives access to a qualified teacher wherever you live, which matters for families far from a good local class and for sisters who prefer a female teacher. And because a lesson on video is private, a shy child or an adult who feels embarrassed to start from the letters can learn without an audience.</p>
      <p>Online learning has real limits too. It needs a stable internet connection, a quiet place and a parent nearby for a young child. It works best one to one, with a live teacher; a recorded video cannot hear and correct you.</p>''', tint=True),
        S('kit', 'What You Need to Start', '''      <ul>
        <li>A phone, tablet or computer with a camera and a microphone.</li>
        <li>A stable internet connection. Lessons run on Zoom or a similar app.</li>
        <li>A mushaf or a Qaida book, and a notebook.</li>
        <li>A quiet place and a regular time, ideally the same days each week.</li>
        <li>For young children, a parent nearby for the first lessons.</li>
      </ul>'''),
        S('teacher', 'How to Choose an Online Quran Teacher', '''      <p>This is the decision that matters most. Ask these questions before you book.</p>
      <ol>
        <li><strong>Is the class one to one?</strong> A group class means each student gets a few minutes. One to one means the teacher hears every word you say.</li>
        <li><strong>Is the teacher qualified?</strong> Ask whether the teacher holds an Ijazah (a certificate of reciting the whole Quran back to a qualified teacher) and ask for the teacher&rsquo;s name. A school that will not name its teachers is a warning sign.</li>
        <li><strong>Will you keep the same teacher?</strong> A teacher who sees you every week knows where you slipped last time.</li>
        <li><strong>Is there a free trial?</strong> A trial lets you hear the teacher before you pay.</li>
        <li><strong>Are the fees and refund rules written down?</strong> You should know the monthly fee, how you pay and what happens if you stop.</li>
        <li><strong>Can a parent sit in?</strong> For children, you should be able to join the lesson and ask for a record of progress.</li>
        <li><strong>Is there a female teacher</strong> if you or your daughter wants one, at no extra cost?</li>
      </ol>''', tint=True, label='Choosing a teacher'),
        S('flags', 'Red Flags to Avoid', '''      <ul>
        <li>No teacher names, no details about qualifications.</li>
        <li>A different teacher every lesson.</li>
        <li>Pressure to pay for months or a year before you have had a trial class.</li>
        <li>Promises like “read the whole Quran in 30 days”. Learning is steady; no honest teacher can promise it.</li>
        <li>Group classes sold as one to one.</li>
      </ul>'''),
        S('cost', 'How Much Does It Cost?', '''      <p>Prices vary widely. In general you pay by the month for a set number of lessons. At QuranlyHub, classes cost CAD 42.72 a month for 8 classes or CAD 56.95 a month for 16 classes, and Tafseer costs CAD 100 a month for 12 classes. See the <a href="/pricing/">pricing page</a> for the full list and the refund rules. The first class is free.</p>''', tint=True),
        S('tips', 'Tips to Get the Most from Online Lessons', '''      <ul>
        <li>Practise a little every day, not once a week.</li>
        <li>Read aloud. Your voice is the thing the teacher corrects.</li>
        <li>Write down every mistake the teacher corrects and read that line again.</li>
        <li>Review the monthly progress report and ask what to work on.</li>
        <li>Be patient. A teacher who sees steady effort will move you forward at the right pace.</li>
      </ul>
      <p>If you would like to try, QuranlyHub offers a free 30-minute <a href="/free-trial/">trial class</a> with a real teacher, one to one on Zoom. Read more about how the academy works on the <a href="/about-us/">About Us</a> page, or about the <a href="/our-teachers/">teachers</a>.</p>'''),
    ],
    faq=[
        ('Can I really learn the Quran online?', 'Yes, when the class is live and one to one. A teacher can hear your recitation and correct it on video. Recorded lessons alone cannot do that.'),
        ('Where should a beginner start?', 'With the Arabic letters and the Noorani Qaida. After that comes reading the Quran, then Tajweed.'),
        ('How long does it take to learn to read the Quran?', 'It varies with age, daily practice and the starting point. A beginner usually spends several months on the Qaida before reading the mushaf. A good teacher will tell you honestly where you are.'),
        ('Can adults learn the Quran online from zero?', 'Yes. Adults and new Muslims start with the letters, at their own pace, and many find online lessons easier to fit around work.'),
        ('Is there a free way to start?', 'Yes. You can start with the free Arabic alphabet chart and the free Noorani Qaida reader on this site, and book a free trial class when you are ready for a teacher.'),
    ],
    related=['arabic-alphabet-for-quran-readers', 'tajweed-rules', 'noon-sakinah-and-tanween-rules'],
))


# ================================================================= 6. MEEM SAKINAH
ARTICLES.append(dict(
    slug='meem-sakinah-rules',
    date='2026-12-22',
    title='Meem Sakinah Rules: Ikhfa, Idgham, Izhar',
    desc='The three meem sakinah rules in tajweed: ikhfa shafawi, idgham shafawi and izhar shafawi, with the letters, Quran examples, ghunnah and common mistakes.',
    h1='Meem Sakinah Rules: Ikhfa Shafawi, Idgham Shafawi and Izhar Shafawi',
    eyebrow='Free guide &middot; Tajweed',
    lead='A meem with a sukoon has only three rules, and they depend on the one letter that follows it. This guide gives the three rules, the letters, examples from the Quran, how long to hold ghunnah and the mistakes teachers hear most.',
    perks=['3 rules, simple letters', 'Quran examples', 'Ghunnah explained'],
    sections=lambda: [
        S('what', 'What Is Meem Sakinah?', f'''      <p><strong>Meem sakinah</strong> is a meem with a sukoon (no vowel), as in {AR('هُمْ')} and {AR('لَكُمْ')}. It is called <em>shafawi</em> (of the lips) because the meem is made with the lips. The rule depends on the letter that comes right after it, even if that letter starts the next word.</p>
      <div class="table-wrap"><table><caption class="pt-sr">The three meem sakinah rules</caption>
      <thead><tr><th scope="col">Rule</th><th scope="col">Next letter</th><th scope="col">What you do</th><th scope="col">Ghunnah</th></tr></thead>
      <tbody>
      <tr><th scope="row">Ikhfa shafawi</th><td lang="ar" dir="rtl" class="ar-cell">ب</td><td>Hide the meem; the lips only touch lightly</td><td>Yes, about 2 counts</td></tr>
      <tr><th scope="row">Idgham shafawi</th><td lang="ar" dir="rtl" class="ar-cell">م</td><td>Merge the two meems into one with a shaddah</td><td>Yes, about 2 counts</td></tr>
      <tr><th scope="row">Izhar shafawi</th><td>the other 26 letters</td><td>Say the meem clearly, lips closing fully</td><td>No extra</td></tr>
      </tbody></table></div>
      <p class="table-note">The names are Arabic: <em>ikhfa</em> means hiding, <em>idgham</em> means merging and <em>izhar</em> means making clear.</p>''', label='The basics'),
        S('ikhfa', '1. Ikhfa Shafawi: Meem Followed by Baa', f'''      <p>When a meem sakinah is followed by baa, the meem is not pressed hard and not dropped. The lips touch gently, the sound rings through the nose for about two counts, and then the baa is said. Both letters use the lips, so it is easy to press too hard on one of them.</p>
      <ul>
        {ex('تَرْمِيهِم بِحِجَارَةٍ', 'tarmeehim bihijaaratin', 'meem sakinah, then baa (Surah Al-Fil, 105:4)')}
        {ex('وَهُم بِالْآخِرَةِ', 'wa hum bil-aakhirati', 'meem sakinah, then baa (Surah An-Naml, 27:3)')}
      </ul>
      <p>Teachers describe the touch of the lips in slightly different ways, so follow what your own teacher shows you. What all agree on is the ghunnah and that the meem is not said with a full, hard closure.</p>''', tint=True, label='Rule 1'),
        S('idgham', '2. Idgham Shafawi: Meem Followed by Meem', f'''      <p>When a meem sakinah is followed by another meem, the first is merged into the second. You say one meem with a shaddah and hold the ghunnah for about two counts. This rule is also called <em>idgham mithlayn saghir</em>, because the two letters are the same and the first is silent.</p>
      <ul>
        {ex('لَهُم مَّا', 'lahum maa', 'the first meem merges into the second')}
        {ex('أَمْ مَّنْ', 'am man', 'merged, with ghunnah on the doubled meem')}
      </ul>''', label='Rule 2'),
        S('izhar', '3. Izhar Shafawi: Meem Followed by Any Other Letter', f'''      <p>For every other letter, say the meem clearly: lips close, the sound is produced, and you move on. There is no merging and no hiding. Be careful before <strong>waaw</strong> and <strong>faa</strong>, because these letters are also made with the lips and beginners often hide the meem by mistake.</p>
      <ul>
        {ex('لَكُمْ دِينُكُمْ', 'lakum deenukum', 'meem, then daal (Surah Al-Kafirun, 109:6)')}
        {ex('هُمْ فِيهَا', 'hum feehaa', 'meem, then faa: say the meem clearly')}
        {ex('عَلَيْهِمْ وَلَا', 'alayhim walaa', 'meem, then waaw (Surah Al-Fatihah, 1:7)')}
      </ul>''', tint=True, label='Rule 3'),
        S('fatihah', 'Meem Sakinah in Surah Al-Fatihah', f'''      <p>Surah Al-Fatihah has two meem sakinah, both in the last verse, and both are izhar shafawi: {AR('عَلَيْهِمْ غَيْرِ')} (meem, then ghayn) and {AR('عَلَيْهِمْ وَلَا')} (meem, then waaw). It has no ikhfa shafawi and no idgham shafawi. That makes it a good first surah for practising a clear, relaxed meem.</p>''', label='A practical example'),
        S('ghunnah', 'How Long Is Ghunnah?', f'''      <p>Ghunnah is the nasal sound of noon and meem. For meem sakinah it appears in ikhfa shafawi and idgham shafawi. It is also found on a noon or meem with a shaddah, as in {AR('ثُمَّ')} and {AR('إِنَّ')}. The usual measure is about two counts, where one count is the time of folding a finger at an even pace. If your ghunnah is shorter than that, the rule is not complete; if it is much longer, the recitation drags.</p>''', tint=True),
        S('mistakes', 'Common Mistakes with Meem Sakinah', '''      <ul>
        <li>Pressing the lips hard before baa, so the meem becomes a full closure instead of ikhfa.</li>
        <li>Skipping the ghunnah in idgham, so the doubled meem sounds like a single plain meem.</li>
        <li>Hiding the meem before waaw or faa, which turns izhar into ikhfa.</li>
        <li>Mixing the noon and meem rules. Noon sakinah has four rules and meem sakinah has three; they do not use the same letters.</li>
      </ul>
      <p>The fastest fix is to record yourself reading five verses and listen for each meem. A teacher listening live will catch these faster than reading a rule on a page.</p>'''),
        S('next', 'What to Learn Next', '''      <p>If you have not yet learned noon sakinah, read <a href="/free-resources/noon-sakinah-and-tanween-rules/">Noon Sakinah and Tanween Rules</a> next. Then continue with <a href="/free-resources/qalqalah-and-madd-rules/">qalqalah and madd</a>. The full list, in the order to learn it, is in <a href="/free-resources/tajweed-rules/">Tajweed Rules for Beginners</a>. For correction by a teacher, see the <a href="/courses/quran-reading-tajweed/">Quran reading with Tajweed course</a>.</p>''', tint=True),
    ],
    faq=[
        ('What are the three rules of meem sakinah?', 'Ikhfa shafawi (meem followed by baa), idgham shafawi (meem followed by meem) and izhar shafawi (meem followed by any other letter).'),
        ('Why is it called shafawi?', 'Shafawi means of the lips. The meem, and the baa that follows it in ikhfa, are made with the lips.'),
        ('Is there ghunnah in izhar shafawi?', 'No extra ghunnah is added. The meem is said clearly and briefly, with the lips closing fully, then you move to the next letter.'),
        ('How many counts is ghunnah?', 'About two counts in ikhfa shafawi and idgham shafawi, where a count is the time of folding a finger at an even pace.'),
        ('What is the difference between meem sakinah and noon sakinah rules?', 'Noon sakinah and tanween have four rules (izhar, idgham, iqlab, ikhfa) and depend on 28 letters in four groups. Meem sakinah has three rules and mainly depends on whether the next letter is baa, meem or something else.'),
        ('Which rules does Surah Al-Fatihah have for meem sakinah?', 'Only izhar shafawi, twice, in the last verse: before ghayn and before waaw.'),
    ],
    related=['noon-sakinah-and-tanween-rules', 'tajweed-rules', 'qalqalah-and-madd-rules'],
))


# ================================================================= 7. MAKHARIJ
ARTICLES.append(dict(
    slug='makharij-al-huroof',
    date='2026-12-22',
    title='Makharij al Huroof: Arabic Letter Exit Points',
    desc='Makharij al huroof explained: the 5 areas and 17 exit points of the Arabic letters in tajweed, with a chart, examples, and fixes for common mix-ups.',
    h1='Makharij al Huroof: The 17 Exit Points of the Arabic Letters',
    eyebrow='Free guide &middot; Tajweed',
    lead='Makharij al huroof means the places where Arabic letters come from. There are five general areas and seventeen exact points. This guide shows each point with its letters, the standard way to test a letter, and the mix-ups that Urdu and English speakers make most.',
    perks=['5 areas, 17 points', 'Letter chart', 'Common mix-ups'],
    sections=lambda: [
        S('what', 'What Does Makharij Mean?', f'''      <p><strong>Makhraj</strong> (plural <strong>makharij</strong>) is the exit point of a sound: the exact place in the throat, tongue, lips or nose where a letter is formed. <em>Al-huroof</em> means the letters. Getting the makhraj right is the first thing a reciter learns, because two letters said from the wrong place can sound like different letters, and the meaning of a word can change.</p>
      <p>The scholars of tajweed group the points into five general areas. The most widely taught count is <strong>17 exact points</strong>. A few teachers count differently (for example 14 or 16), but the letters and the places are the same; they only group them differently. This guide uses 17, the count most teachers use.</p>
      <div class="table-wrap"><table><caption class="pt-sr">The five areas and the number of exit points in each</caption>
      <thead><tr><th scope="col">Area</th><th scope="col">Arabic name</th><th scope="col">Points</th><th scope="col">Letters</th></tr></thead>
      <tbody>
      <tr><th scope="row">Open space of mouth and throat</th><td>al-jawf</td><td>1</td><td>The three long vowels (madd letters)</td></tr>
      <tr><th scope="row">Throat</th><td>al-halq</td><td>3</td><td lang="ar" dir="rtl" class="ar-cell">ء ه ع ح غ خ</td></tr>
      <tr><th scope="row">Tongue</th><td>al-lisan</td><td>10</td><td>18 letters</td></tr>
      <tr><th scope="row">Lips</th><td>ash-shafatan</td><td>2</td><td lang="ar" dir="rtl" class="ar-cell">ف ب م و</td></tr>
      <tr><th scope="row">Nasal passage</th><td>al-khayshum</td><td>1</td><td>Ghunnah</td></tr>
      </tbody></table></div>
      <p class="table-note">1 + 3 + 10 + 2 + 1 = 17 exit points.</p>''', label='The basics'),
        S('jawf', '1. Al-Jawf: The Open Space of the Mouth', f'''      <p>These are not made at a fixed point. The sound travels through the open space of the mouth and throat. They are the three long vowels: <strong>alif</strong> after a fatha, <strong>waaw</strong> after a damma, and <strong>yaa</strong> after a kasra, as in {AR('قَالَ')}, {AR('يَقُولُ')} and {AR('قِيلَ')}. Waaw and yaa are also ordinary consonants with their own makhraj; here they act as stretching letters.</p>''', tint=True, label='Area 1'),
        S('halq', '2. Al-Halq: The Throat (3 Points)', f'''      <p>Six letters, in three pairs from the deepest part of the throat upward.</p>
      <div class="table-wrap"><table><caption class="pt-sr">The three throat exit points</caption>
      <thead><tr><th scope="col">Point</th><th scope="col">Letters</th><th scope="col">Where</th></tr></thead>
      <tbody>
      <tr><th scope="row">Deepest throat</th><td lang="ar" dir="rtl" class="ar-cell">ء ه</td><td>Hamza and haa: the bottom of the throat, closest to the chest</td></tr>
      <tr><th scope="row">Middle throat</th><td lang="ar" dir="rtl" class="ar-cell">ع ح</td><td>&lsquo;ayn and Haa: the middle of the throat</td></tr>
      <tr><th scope="row">Nearest throat</th><td lang="ar" dir="rtl" class="ar-cell">غ خ</td><td>Ghayn and khaa: the top of the throat, nearest the mouth</td></tr>
      </tbody></table></div>
      <p>Most beginners meet their first real difficulty here, because English has no letter like &lsquo;ayn, Haa, ghayn or khaa.</p>''', label='Area 2'),
        S('lisan', '3. Al-Lisan: The Tongue (10 Points)', f'''      <p>The tongue makes eighteen letters, the most of any area. The ten points run from the back of the tongue to its tip.</p>
      <div class="table-wrap"><table><caption class="pt-sr">The ten tongue exit points</caption>
      <thead><tr><th scope="col">#</th><th scope="col">Letters</th><th scope="col">Where on the tongue</th></tr></thead>
      <tbody>
      <tr><th scope="row">1</th><td lang="ar" dir="rtl" class="ar-cell">ق</td><td>The very back of the tongue against the soft palate</td></tr>
      <tr><th scope="row">2</th><td lang="ar" dir="rtl" class="ar-cell">ك</td><td>Slightly forward of qaaf, against the roof of the mouth</td></tr>
      <tr><th scope="row">3</th><td lang="ar" dir="rtl" class="ar-cell">ج ش ي</td><td>The middle of the tongue against the middle of the palate</td></tr>
      <tr><th scope="row">4</th><td lang="ar" dir="rtl" class="ar-cell">ض</td><td>The side edge of the tongue against the upper molars</td></tr>
      <tr><th scope="row">5</th><td lang="ar" dir="rtl" class="ar-cell">ل</td><td>The front edges of the tongue to the tip, against the gum above</td></tr>
      <tr><th scope="row">6</th><td lang="ar" dir="rtl" class="ar-cell">ن</td><td>The tip of the tongue against the gum above the front teeth</td></tr>
      <tr><th scope="row">7</th><td lang="ar" dir="rtl" class="ar-cell">ر</td><td>The tip of the tongue, a little further back than noon</td></tr>
      <tr><th scope="row">8</th><td lang="ar" dir="rtl" class="ar-cell">ط د ت</td><td>The tip of the tongue against the base of the upper front teeth</td></tr>
      <tr><th scope="row">9</th><td lang="ar" dir="rtl" class="ar-cell">ص س ز</td><td>The tip of the tongue near the lower front teeth, with a narrow passage of air</td></tr>
      <tr><th scope="row">10</th><td lang="ar" dir="rtl" class="ar-cell">ظ ذ ث</td><td>The tip of the tongue against the edges of the upper front teeth</td></tr>
      </tbody></table></div>
      <p class="table-note">Descriptions are simplified. The exact contact point is learned by hearing a teacher and copying.</p>''', tint=True, label='Area 3'),
        S('shafatan', '4. Ash-Shafatan: The Lips (2 Points)', f'''      <ul>
        <li><strong>Faa</strong> {AR('ف')}: the inside of the lower lip against the edges of the upper front teeth.</li>
        <li><strong>Baa, meem and waaw</strong> {AR('ب م و')}: both lips. For <em>baa</em> the lips close with the wet parts of the lips; for <em>meem</em> they close more lightly, with the sound going through the nose; for <em>waaw</em> the lips are rounded and left open.</li>
      </ul>''', label='Area 4'),
        S('khayshum', '5. Al-Khayshum: The Nasal Passage (1 Point)', '''      <p>This is the origin of <strong>ghunnah</strong>, the nasal sound of noon and meem, especially when they carry a shaddah or are hidden or merged. It is not a letter of its own. You can feel it by pinching the nose lightly while holding the sound: it should change or stop. See <a href="/free-resources/noon-sakinah-and-tanween-rules/">Noon Sakinah and Tanween Rules</a> and <a href="/free-resources/meem-sakinah-rules/">Meem Sakinah Rules</a>.</p>''', tint=True, label='Area 5'),
        S('test', 'How to Test a Makhraj', f'''      <p>Teachers use a simple method. Say the letter with a sukoon after a hamza with a fatha, for example {AR('أَبْ')}, {AR('أَتْ')}, {AR('أَثْ')}. The sukoon makes the letter stop, so you can feel exactly where it is made. Repeat it slowly, then with each of the three vowels. Do this with a teacher listening, because you cannot reliably judge your own pronunciation.</p>''', label='Practice'),
        S('mixups', 'Common Mix-Ups for Urdu and English Speakers', f'''      <ul>
        <li><strong>Seen, Saad and thaa.</strong> Urdu speakers often say all three as an ordinary &ldquo;s&rdquo;. Saad is heavy; thaa is made with the tongue between the teeth.</li>
        <li><strong>Zaay, dhaal, Daad and Zaa.</strong> In everyday Urdu these four collapse into one &ldquo;z&rdquo;. In the Quran each has its own makhraj.</li>
        <li><strong>&lsquo;ayn and hamza.</strong> &lsquo;ayn is a squeezed sound in the middle of the throat; hamza is a short stop at the very bottom. They are not interchangeable.</li>
        <li><strong>Haa and haa.</strong> The deep Haa ({AR('ح')}) and the light haa ({AR('ه')}) come from different throat points.</li>
        <li><strong>Qaaf and kaaf.</strong> Qaaf is far back and heavy; kaaf is forward and light.</li>
        <li><strong>Taa and Taa.</strong> The light {AR('ت')} and the heavy {AR('ط')} share a point but differ in weight.</li>
      </ul>
      <p>English speakers also find &lsquo;ayn, ghayn, khaa and qaaf hardest because English has no matching sound. The heavy and light qualities are covered in <a href="/free-resources/tajweed-rules/">Tajweed Rules for Beginners</a>.</p>''', tint=True),
        S('next', 'What to Learn Next', '''      <p>Start by learning the shapes and names of the letters in the <a href="/free-resources/arabic-alphabet-for-quran-readers/">Arabic alphabet chart</a>. Then learn the rules that depend on makharij: <a href="/free-resources/noon-sakinah-and-tanween-rules/">noon sakinah</a>, <a href="/free-resources/meem-sakinah-rules/">meem sakinah</a> and <a href="/free-resources/qalqalah-and-madd-rules/">qalqalah and madd</a>. A teacher who can hear the exact place you make each letter is the fastest way to fix a wrong sound; see the <a href="/courses/quran-reading-tajweed/">Quran reading with Tajweed course</a>.</p>'''),
    ],
    faq=[
        ('What does makharij al huroof mean?', 'It means the exit points of the letters: the places in the throat, tongue, lips or nose where each Arabic letter is formed.'),
        ('How many makharij are there?', 'Most teachers count 17 exact points in five general areas: 1 in the open space (jawf), 3 in the throat, 10 on the tongue, 2 on the lips and 1 in the nasal passage. Some count 14 or 16, grouping the same places differently.'),
        ('Which letters come from the throat?', 'Six: hamza and haa from the deepest part, ‘ayn and Haa from the middle, and ghayn and khaa from the part nearest the mouth.'),
        ('How many letters come from the lips?', 'Four: faa, baa, meem and waaw. Faa uses the lower lip and upper teeth; the other three use the two lips.'),
        ('Why do Urdu speakers find some letters hard?', 'Urdu merges several Arabic sounds. For example seen, Saad and thaa are often said as one “s”, and zaay, dhaal, Daad and Zaa as one “z”. In the Quran each has its own exit point.'),
        ('Can I learn makharij without a teacher?', 'You can learn the places from a book, but you cannot reliably judge your own sound. A teacher listens, corrects the exact point and has you repeat it.'),
    ],
    related=['tajweed-rules', 'arabic-alphabet-for-quran-readers', 'noon-sakinah-and-tanween-rules'],
))
