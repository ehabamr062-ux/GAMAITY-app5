import re

with open('index.html', 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Add fields to Member Modal
member_modal_addition = """
                    <div class="grid grid-cols-2 gap-4">
                        <div>
                            <label class="block text-sm text-gray-400 mb-1">عدد الأسهم</label>
                            <input type="number" id="member-shares" class="input-dark" step="0.25" value="1" min="0.25">
                        </div>
                        <div>
                            <label class="block text-sm text-gray-400 mb-1">ترتيب القبض (الدور)</label>
                            <input type="number" id="member-order" class="input-dark" min="1">
                        </div>
                    </div>
                    <div class="grid grid-cols-2 gap-4">
                        <div>
                            <label class="block text-sm text-gray-400 mb-1">الضامن (اختياري)</label>
                            <input type="text" id="member-guarantor" class="input-dark" placeholder="اسم الضامن">
                        </div>
                        <div>
                            <label class="block text-sm text-gray-400 mb-1">رقم هاتف الضامن</label>
                            <input type="tel" id="member-guarantor-phone" class="input-dark" placeholder="رقم هاتف الضامن">
                        </div>
                    </div>
"""
content = content.replace('                    <div>\n                        <label class="block text-sm text-gray-400 mb-1">الجمعية المشارك بها</label>', member_modal_addition + '                    <div>\n                        <label class="block text-sm text-gray-400 mb-1">الجمعية المشارك بها</label>')

# 2. Update saveMember function
old_assoc_line = "const assocId = document.getElementById('member-association').value;"
new_assoc_line = """const assocId = document.getElementById('member-association').value;
            const shares = parseFloat(document.getElementById('member-shares').value) || 1;
            const order = parseInt(document.getElementById('member-order').value) || null;
            const guarantor = document.getElementById('member-guarantor').value;
            const guarantorPhone = document.getElementById('member-guarantor-phone').value;"""
content = content.replace(old_assoc_line, new_assoc_line)

content = content.replace("members[mIndex] = { ...members[mIndex], name, phone, assocId };", "members[mIndex] = { ...members[mIndex], name, phone, assocId, shares, order, guarantor, guarantorPhone };")
content = content.replace("const newMember = { id: newId.toString(), name, phone, assocId };", "const newMember = { id: newId.toString(), name, phone, assocId, shares, order, guarantor, guarantorPhone };")

old_open_1 = "document.getElementById('member-association').value = member.assocId;"
new_open_1 = """document.getElementById('member-association').value = member.assocId;
                document.getElementById('member-shares').value = member.shares || 1;
                document.getElementById('member-order').value = member.order || '';
                document.getElementById('member-guarantor').value = member.guarantor || '';
                document.getElementById('member-guarantor-phone').value = member.guarantorPhone || '';"""
content = content.replace(old_open_1, new_open_1)

old_open_2 = "document.getElementById('member-id').value = '';"
new_open_2 = """document.getElementById('member-id').value = '';
                document.getElementById('member-shares').value = '1';
                document.getElementById('member-order').value = '';
                document.getElementById('member-guarantor').value = '';
                document.getElementById('member-guarantor-phone').value = '';"""
content = content.replace(old_open_2, new_open_2)

# 3. Add Payouts logic and localstorage
content = content.replace("let payments = JSON.parse(localStorage.getItem('sahl_payments')) || [];", "let payments = JSON.parse(localStorage.getItem('sahl_payments')) || [];\n        let payouts = JSON.parse(localStorage.getItem('sahl_payouts')) || [];")
content = content.replace("if (typeof payments !== 'undefined') localStorage.setItem('sahl_payments', JSON.stringify(payments));", "if (typeof payments !== 'undefined') localStorage.setItem('sahl_payments', JSON.stringify(payments));\n            if (typeof payouts !== 'undefined') localStorage.setItem('sahl_payouts', JSON.stringify(payouts));")

# 4. View Association modifications (Shuffle, Payout buttons, display shares and guarantor)
header_old = '<h3 class="text-xl font-bold mb-1 gold-gradient-text" id="view-assoc-name">تفاصيل الجمعية</h3>'
header_new = """<div class="flex justify-between items-center mb-1"><h3 class="text-xl font-bold gold-gradient-text" id="view-assoc-name">تفاصيل الجمعية</h3><button onclick="shuffleMembers()" class="bg-[#1a1a1a] border border-[#d4af37] text-[#d4af37] px-3 py-1 rounded hover:bg-[#d4af37] hover:text-black text-xs transition"><i class="fas fa-random ml-1"></i>قرعة عشوائية</button></div>"""
content = content.replace(header_old, header_new)

view_assoc_logic_old = """const membersContainer = document.getElementById('view-assoc-members');
            if (assocMembers.length === 0) {"""
view_assoc_logic_new = """
            // Sort by order 
            assocMembers.sort((a,b) => (a.order||999) - (b.order||999));
            window.currentViewAssocId = id;

            const membersContainer = document.getElementById('view-assoc-members');
            if (assocMembers.length === 0) {"""
content = content.replace(view_assoc_logic_old, view_assoc_logic_new)

# Member loop replacement
regex_member_loop = re.compile(r'return `<div class="flex items-center justify-between p-3 bg-\[#1a1a1a\] rounded-lg">.*?</div>`;\s*\}\)\.join\(\'\'\);', re.DOTALL)
new_loop = """
                    const hasPayout = payouts.some(p => p.memberId === m.id && p.assocId === id);
                    const expectedPay = ((m.shares || 1) * assoc.shareValue).toLocaleString();
                    
                    // Late Penalty (if day > 10 and not paid)
                    const isLate = !hasPaid && new Date().getDate() > 10;
                    const lateBadge = isLate ? `<span class="bg-red-600 outline outline-1 outline-red-400 px-1 rounded mr-2 text-[10px] animate-pulse text-white">متأخر⚠️</span>` : '';
                    
                    // WhatsApp message
                    const waMsg = encodeURIComponent(`عزيزي ${m.name}، نود تذكيرك بقسط جمعية ${assoc.name} وقيمته ${expectedPay} ج.م. شكراً لك.`);
                    
                    return `<div class="flex flex-col md:flex-row items-start md:items-center justify-between p-3 bg-[#1a1a1a] rounded-lg gap-3">
                        <div class="flex flex-col gap-1 w-full md:w-auto">
                            <div class="flex items-center gap-2">
                                <span class="text-xs font-bold px-2 py-1 rounded-sm border ${badgeColor}">${ordinalLabel}</span>
                                <span class="font-bold text-sm text-gray-200">${m.name}${lateBadge}</span>
                            </div>
                            <div class="text-xs text-[#d4af37] pr-2">
                                الأسهم: ${m.shares || 1} &mdash; المطلوب: ${expectedPay} ج.م
                            </div>
                            ${m.guarantor ? `<div class="text-[10px] text-gray-500 pr-2 pt-1"><i class="fas fa-shield-alt ml-1"></i>ضامن: ${m.guarantor} - ${m.guarantorPhone}</div>` : ''}
                        </div>
                        
                        <div class="flex items-center gap-2 justify-end w-full md:w-auto">
                            <a href="https://wa.me/${m.phone}?text=${waMsg}" target="_blank" title="تذكير واتساب" class="text-green-500 hover:text-green-400 bg-green-900/20 p-2 rounded-full"><i class="fab fa-whatsapp text-lg"></i></a>
                            <span class="text-xs px-3 py-1.5 rounded border border-transparent ${hasPaid ? 'bg-green-900/40 text-green-400 border-green-800' : 'bg-red-900/30 text-red-400 border-red-800'}">${hasPaid ? '<i class="fas fa-check"></i> تم الدفع' : '<i class="fas fa-clock"></i> لم يدفع'}</span>
                            ${hasPayout 
                                ? `<span class="text-xs px-3 py-1.5 rounded bg-blue-900/40 text-blue-400 border border-blue-800"><i class="fas fa-handshake ml-1"></i>تم التسليم</span>` 
                                : `<button onclick="payoutMember('${m.id}', '${id}')" class="text-xs px-3 py-1.5 rounded gold-btn hover:text-black"><i class="fas fa-hand-holding-usd ml-1"></i>تسليم</button>`}
                        </div>
                    </div>`;
                }).join('');"""
content = regex_member_loop.sub(new_loop, content)


# Add Payouts and Shuffle Functions
additional_functions = """
        function payoutMember(memberId, assocId) {
            if(confirm('تأكيد تسليم مبالغ الجمعية (القبض) لهذا العضو؟')) {
                payouts.push({ id: Date.now(), memberId, assocId, date: new Date().toLocaleDateString() });
                saveDataToStorage();
                playSound('success');
                addLog('تم تسليم القبض لعضو', 'green');
                viewAssociation(assocId);
            }
        }
        
        function shuffleMembers() {
            if(!window.currentViewAssocId) return;
            if(!confirm('هل أنت متأكد من عمل قرعة عشوائية وإعادة ترتيب أدوار كل الأعضاء في هذه الجمعية؟ (سيتم حفظ الترتيب الجديد)')) return;
            
            let assocMembers = members.filter(m => m.assocId === window.currentViewAssocId);
            // Fisher-Yates shuffle
            for (let i = assocMembers.length - 1; i > 0; i--) {
                const j = Math.floor(Math.random() * (i + 1));
                [assocMembers[i], assocMembers[j]] = [assocMembers[j], assocMembers[i]];
            }
            
            // Assign new order
            assocMembers.forEach((m, idx) => {
                const globalIdx = members.findIndex(orig => orig.id === m.id);
                if(globalIdx > -1) {
                    members[globalIdx].order = idx + 1;
                }
            });
            
            saveDataToStorage();
            playSound('success');
            addLog('تمت القرعة العشوائية وتحديث الأدوار', 'blue');
            viewAssociation(window.currentViewAssocId);
            renderMembers();
        }
"""
content = content.replace('// --- Members CRUD Logic ---', additional_functions + '\n        // --- Members CRUD Logic ---')

# Render members array update to show shares and order
content = content.replace('<th class="p-4">الجمعية</th>', '<th class="p-4">الجمعية (الأسهم - الدور)</th>')
content = content.replace('<td class="p-4">${assoc.name}</td>', '<td class="p-4 text-sm">${assoc.name}<br><span class="text-xs text-[#d4af37]">أسهم: ${m.shares || 1} | دور: ${m.order || "-"}</span></td>')

with open('index.html', 'w', encoding='utf-8') as f:
    f.write(content)
print("Updated successfully")
