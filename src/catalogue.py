"""Authored guidance. The English descriptions alone are the retrieval corpus."""
TRAI = ("TRAI", "https://www.trai.gov.in/sites/default/files/2025-08/PR_No.71of2025.pdf")
MHA = ("Ministry of Home Affairs", "https://www.pib.gov.in/PressReleasePage.aspx?PRID=2020570&lang=2&reg=48")
NPCI = ("NPCI", "https://www.npci.org.in/fraud-awareness")
DOT = ("Department of Telecommunications", "https://sancharsaathi.gov.in/SancharSaathiDocuments/ImportantDocuments/DoT%20Press%20Release-%20Hon%27ble%20Union%20Minister%20of%20Communications%20Shri%20Ashwini%20Vaishnaw%20launches%20Digital%20Intelligence%20Platform%20%26%20Chakshu%20Module%20on%20Sanchar%20Saathi%20-%2004.03.2024.pdf")
RBI = ("Reserve Bank of India", "https://rbi.org.in/Scripts/BS_PressReleaseDisplay.aspx?prid=53185")


def card(code, source, text, en, hi, mr):
    return dict(id=code, source=source[0], url=source[1], text=text,
                en=list(en), hi=list(hi), mr=list(mr))


CARDS = [
    card("sim", TRAI,
         "A caller claims to be the telecom regulator TRAI. They threaten to disconnect my mobile number or block my SIM unless I urgently verify my identity or update KYC.",
         ("SIM disconnection threat", "End the call. Check your number with your mobile operator through its official app or shop."),
         ("सिम बंद करने की धमकी", "कॉल काटें। अपने मोबाइल ऑपरेटर के आधिकारिक ऐप या स्टोर से खुद जाँच करें।"),
         ("सिम बंद करण्याची धमकी", "कॉल बंद करा. तुमच्या मोबाइल कंपनीच्या अधिकृत ॲप किंवा दुकानातून खात्री करा.")),
    card("parcel", MHA,
         "An alleged police or customs officer says a courier parcel in my name contains illegal goods or drugs. They keep me on a video call under digital arrest and demand money to clear the case.",
         ("Parcel and digital arrest", "End the call. Do not transfer money under pressure. Contact the police through an independently verified channel."),
         ("पार्सल और डिजिटल अरेस्ट", "कॉल काटें। दबाव में पैसे न भेजें। पुलिस से ऐसे नंबर पर संपर्क करें जिसकी पुष्टि आपने खुद की हो।"),
         ("पार्सल आणि डिजिटल अटक", "कॉल बंद करा. दबावाखाली पैसे पाठवू नका. स्वतः खात्री केलेल्या क्रमांकावर पोलिसांशी संपर्क साधा.")),
    card("receive", NPCI,
         "A buyer promises to send me money, a reward or a refund. They ask me to scan their QR code and enter my UPI PIN to receive the payment.",
         ("UPI request to receive money", "Do not scan a buyer’s QR code or enter your UPI PIN to receive money. Check your own bank app for the credit."),
         ("पैसे पाने के नाम पर यूपीआई पिन", "पैसे पाने के लिए खरीदार का क्यूआर कोड स्कैन न करें और यूपीआई पिन न डालें। अपने बैंक ऐप में रकम जाँचें।"),
         ("पैसे मिळवण्यासाठी यूपीआय पिन", "पैसे मिळवण्यासाठी खरेदीदाराचा क्यूआर कोड स्कॅन करू नका किंवा यूपीआय पिन टाकू नका. बँकेच्या ॲपमध्ये जमा रक्कम तपासा.")),
    card("power", DOT,
         "A message threatens to cut off my electricity tonight over an unpaid power bill. It tells me to contact an unfamiliar number or use a payment link immediately.",
         ("Electricity cutoff threat", "Check your bill directly with the electricity provider using its official site or a number printed on a previous bill."),
         ("बिजली काटने की धमकी", "बिजली कंपनी की आधिकारिक वेबसाइट या पुराने बिल पर छपे नंबर से खुद बकाया जाँचें।"),
         ("वीज तोडण्याची धमकी", "वीज कंपनीच्या अधिकृत संकेतस्थळावर किंवा जुन्या बिलावरील क्रमांकावर थकबाकी तपासा.")),
    card("tower", TRAI,
         "An agent offers monthly rent to install a mobile phone tower on my roof or land. They want advance registration fees and show a supposed approval letter from TRAI.",
         ("Mobile tower advance fee", "Do not pay an upfront fee based on a letter or call. Verify the offer independently with the named telecom company."),
         ("मोबाइल टावर के लिए अग्रिम शुल्क", "पत्र या कॉल के आधार पर पहले पैसे न दें। संबंधित टेलीकॉम कंपनी से खुद प्रस्ताव की पुष्टि करें।"),
         ("मोबाइल टॉवरसाठी आगाऊ शुल्क", "पत्र किंवा कॉलवरून आगाऊ पैसे देऊ नका. संबंधित दूरसंचार कंपनीकडे प्रस्तावाची स्वतः खात्री करा.")),
    card("relative", MHA,
         "Someone claiming to be a police officer says my child or a family member is in custody after a crime or accident and demands an immediate payment for their release.",
         ("A relative supposedly in custody", "End the call. Contact your relative or another trusted person using a saved number before acting."),
         ("रिश्तेदार की हिरासत का दावा", "कॉल काटें। आगे कुछ करने से पहले अपने रिश्तेदार या भरोसेमंद व्यक्ति से पहले से सेव नंबर पर बात करें।"),
         ("नातेवाईक ताब्यात असल्याचा दावा", "कॉल बंद करा. आधीपासून जतन केलेल्या क्रमांकावर नातेवाईकाशी किंवा विश्वासू व्यक्तीशी बोला.")),
    card("remote", NPCI,
         "A customer support agent offers to fix a failed transaction or help with a refund by asking me to install a remote access app and share my phone screen.",
         ("Remote support request", "Do not install an app or share your screen at a stranger’s request. Use support inside your bank’s official app."),
         ("स्क्रीन शेयर करने की माँग", "अजनबी के कहने पर ऐप इंस्टॉल या स्क्रीन शेयर न करें। बैंक के आधिकारिक ऐप से सहायता लें।"),
         ("स्क्रीन शेअर करण्याची मागणी", "अनोळखी व्यक्तीच्या सांगण्यावरून ॲप इन्स्टॉल किंवा स्क्रीन शेअर करू नका. बँकेच्या अधिकृत ॲपमधून मदत घ्या.")),
    card("invest", NPCI,
         "A group on social media promises guaranteed high profits on stock market investments and wants me to deposit money in a trading platform suggested by the group.",
         ("Guaranteed investment returns", "Pause the transfer. Verify the platform and intermediary independently through the relevant regulator."),
         ("निवेश पर पक्के मुनाफे का वादा", "पैसे भेजने से पहले रुकें। संबंधित नियामक से प्लेटफ़ॉर्म और बिचौलिये की स्वतंत्र रूप से जाँच करें।"),
         ("गुंतवणुकीवर हमखास नफ्याचे आश्वासन", "पैसे पाठवण्याआधी थांबा. संबंधित नियामकाकडून प्लॅटफॉर्म आणि मध्यस्थाची स्वतंत्रपणे पडताळणी करा.")),
]
