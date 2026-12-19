"""
Builds verified JSON datasets for:
1. All 38 Tamil Nadu Districts (with Tamil Unicode names, Taluks, Blocks, and Villages)
2. 70 Verified Tamil Nadu State & Central Government Welfare Schemes across 18 categories
3. Sample Citizen & Multi-Member Family Profiles + Official Government Sources Registry
"""
import json
from pathlib import Path
from schemes_part1 import SCHEMES_PART_1
from schemes_part2 import SCHEMES_PART_2

DATA_DIR = Path(__file__).resolve().parent.parent / "app" / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

TN_38_DISTRICTS = [
    {"name": "Ariyalur", "name_ta": "அரியலூர்", "region": "Cauvery Delta", "is_coastal": False, "is_delta": True, "is_hill": False,
     "taluks": ["Ariyalur", "Udayarpalayam", "Sendurai", "Andimadam"],
     "blocks": ["Ariyalur", "Jayankondam", "T.Palur", "Sendurai", "Andimadam", "Thirumanur"],
     "villages": ["Keelapalur", "Elakurichi", "Gangaikondacholapuram", "Poyyur", "Sannasinallur"]},
    {"name": "Chengalpattu", "name_ta": "செங்கல்பட்டு", "region": "Northern Coastal", "is_coastal": True, "is_delta": False, "is_hill": False,
     "taluks": ["Chengalpattu", "Tambaram", "Pallavaram", "Thiruporur", "Tirukalukundram", "Madurantakam", "Cheyyur"],
     "blocks": ["Kattankolathur", "St. Thomas Mount", "Thiruporur", "Tirukalukundram", "Madurantakam", "Acharapakkam", "Lathur", "Chithamur"],
     "villages": ["Mamallapuram", "Kovalam", "Singaperumalkoil", "melmaruvathur", "Sadras"]},
    {"name": "Chennai", "name_ta": "சென்னை", "region": "Capital Metro", "is_coastal": True, "is_delta": False, "is_hill": False,
     "taluks": ["Ambattur", "Alandur", "Aminjikarai", "Ayanavaram", "Egmore", "Guindy", "Madhavaram", "Mylapore", "Perambur", "Sholinganallur", "Tondiarpet", "Velachery"],
     "blocks": ["Tondiarpet Zone", "Royapuram Zone", "Thiru-Vi-Ka Nagar Zone", "Anna Nagar Zone", "Adyar Zone", "Sholinganallur Zone"],
     "villages": ["Kasimedu", "Nochikuppam", "Thiruvanmiyur", "Perumbakkam", "kolathur"]},
    {"name": "Coimbatore", "name_ta": "கோயம்புத்தூர்", "region": "Western Kongu", "is_coastal": False, "is_delta": False, "is_hill": True,
     "taluks": ["Coimbatore North", "Coimbatore South", "Pollachi", "Mettupalayam", "Sulur", "Annur", "Kinathukadavu", "Valparai", "Madukkarai", "Anaimalai"],
     "blocks": ["Pollachi North", "Pollachi South", "Karamadai", "Sulur", "Annur", "Thondamuthur", "Kinathukadavu", "Anaimalai", "Periyanaickenpalayam"],
     "villages": ["Negamam", "Sirumugai", "Vellalore", "alandurai", "Somayampalayam"]},
    {"name": "Cuddalore", "name_ta": "கடலூர்", "region": "Coastal & Delta", "is_coastal": True, "is_delta": True, "is_hill": False,
     "taluks": ["Cuddalore", "Chidambaram", "Virudhachalam", "Panruti", "Tittakudi", "Kurinjipadi", "Kattumannarkoil", "Bhuvanagiri"],
     "blocks": ["Cuddalore", "Annagramam", "Panruti", "Kurinjipadi", "Keerapalayam", "Melbhuvanagiri", "Parangipettai", "Kattumannarkoil"],
     "villages": ["Pichavaram", "Devanampattinam", "Vadalur", "Srimushnam", "Lalpet"]},
    {"name": "Dharmapuri", "name_ta": "தர்மபுரி", "region": "North Western", "is_coastal": False, "is_delta": False, "is_hill": False,
     "taluks": ["Dharmapuri", "Harur", "Pappireddipatti", "Pennagaram", "Palacode", "Karimangalam", "Nallampalli"],
     "blocks": ["Dharmapuri", "Nallampalli", "Pennagaram", "Harur", "Morappur", "Pappireddipatti", "Palacode", "Karimangalam"],
     "villages": ["Hogenakkal", "Adhiyamankottai", "Sitheri", "Marandahalli", "Kambainallur"]},
    {"name": "Dindigul", "name_ta": "திண்டுக்கல்", "region": "South Central", "is_coastal": False, "is_delta": False, "is_hill": True,
     "taluks": ["Dindigul East", "Dindigul West", "Palani", "Oddanchatram", "Kodaikanal", "Natham", "Nilakottai", "Vedasandur", "Athoor"],
     "blocks": ["Dindigul", "Athoor", "Reddiarchatram", "Shanarpatti", "Natham", "Nilakottai", "Batlagundu", "Palani", "Oddanchatram", "Kodaikanal"],
     "villages": ["Chinnalapatti", "Vilpatti", "pannaikadu", "Ayakudi", "Ammainaickanur"]},
    {"name": "Erode", "name_ta": "ஈரோடு", "region": "Western Kongu", "is_coastal": False, "is_delta": False, "is_hill": True,
     "taluks": ["Erode", "Gobichettipalayam", "Sathyamangalam", "Bhavani", "Perundurai", "Anthiyur", "Kodumudi", "Modakurichi", "Thalavadi"],
     "blocks": ["Erode", "Modakurichi", "Kodumudi", "Perundurai", "Chennimalai", "Bhavani", "Anthiyur", "Gobichettipalayam", "Sathyamangalam", "Thalavadi"],
     "villages": ["Kodiveri", "bargur", "Vellode", "Sivagiri", "Kugalur"]},
    {"name": "Kallakurichi", "name_ta": "கள்ளக்குறிச்சி", "region": "North Central", "is_coastal": False, "is_delta": False, "is_hill": True,
     "taluks": ["Kallakurichi", "Sankarapuram", "Chinnasalem", "Tirukkoilur", "Ulundurpet", "Kalvarayan Hills"],
     "blocks": ["Kallakurichi", "Chinnasalem", "Rishivandiyam", "Sankarapuram", "Thiagadurgam", "Tirukkoilur", "Ulundurpet", "Kalrayan Hills"],
     "villages": ["Vellimalai", "Kariyalur", "kachirayapalayam", "Elavanasurkottai", "Vadakkanandal"]},
    {"name": "Kancheepuram", "name_ta": "காஞ்சிபுரம்", "region": "Northern", "is_coastal": False, "is_delta": False, "is_hill": False,
     "taluks": ["Kancheepuram", "Sriperumbudur", "Uthiramerur", "Walajabad", "Kundrathur"],
     "blocks": ["Kancheepuram", "Walajabad", "Uthiramerur", "Sriperumbudur", "Kundrathur"],
     "villages": ["Ayyampettai", "Sunguvarchatram", "Parandur", "Thenneri", "Manampathy"]},
    {"name": "Kanniyakumari", "name_ta": "கன்னியாகுமரி", "region": "Southern Tip Coastal", "is_coastal": True, "is_delta": False, "is_hill": False,
     "taluks": ["Agastheeswaram", "Thovalai", "Kalkulam", "Vilavancode", "Killiyoor", "Thiruvattar"],
     "blocks": ["Agastheeswaram", "Thovalai", "Rajakkamangalam", "Kurunthencode", "Thuckalay", "Thiruvattar", "Melpuram", "Munchirai", "Killiyoor"],
     "villages": ["Colachel", "Kanyakumari", "Boothapandi", "Pechiparai", "Thengapattinam"]},
    {"name": "Karur", "name_ta": "கரூர்", "region": "Central Cauvery", "is_coastal": False, "is_delta": True, "is_hill": False,
     "taluks": ["Karur", "Kulithalai", "Krishnarayapuram", "Aravakurichi", "Kadavur", "Manmangalam", "Pugalur"],
     "blocks": ["Karur", "Thanthoni", "Aravakurichi", "K.Paramathi", "Kulithalai", "Krishnarayapuram", "Kadavur", "Thogamalai"],
     "villages": ["Mayanur", "Vangal", "velayuthampalayam", "Pallapatti", "Nangavaram"]},
    {"name": "Krishnagiri", "name_ta": "கிருஷ்ணகிரி", "region": "North Western", "is_coastal": False, "is_delta": False, "is_hill": False,
     "taluks": ["Krishnagiri", "Hosur", "Pochampalli", "Uthangarai", "Denkanikottai", "Shoolagiri", "Bargur", "Anchetty"],
     "blocks": ["Krishnagiri", "Kaveripattinam", "Bargur", "Mathur", "Uthangarai", "Hosur", "Shoolagiri", "Kelamangalam", "Thally"],
     "villages": ["Kaveripattinam", "Rayakottai", "Berigai", "Thally", "Pochampalli"]},
    {"name": "Madurai", "name_ta": "மதுரை", "region": "Southern Vaigai", "is_coastal": False, "is_delta": False, "is_hill": False,
     "taluks": ["Madurai North", "Madurai South", "Madurai East", "Madurai West", "Melur", "Vadipatti", "Usilampatti", "Peraiyur", "Thirumangalam", "Kalligudi"],
     "blocks": ["Madurai East", "Madurai West", "Thiruparankundram", "Melur", "Kottampatti", "Vadipatti", "Alanganallur", "Usilampatti", "Chellampatti", "Thirumangalam"],
     "villages": ["Alanganallur", "Palamedu", "Keelavalavu", "T.Kallupatti", "Sholavandan"]},
    {"name": "Mayiladuthurai", "name_ta": "மயிலாடுதுறை", "region": "Cauvery Delta Coastal", "is_coastal": True, "is_delta": True, "is_hill": False,
     "taluks": ["Mayiladuthurai", "Sirkazhi", "Tharangambadi", "Kuthalam"],
     "blocks": ["Mayiladuthurai", "Kuthalam", "Sembanarkoil", "Sirkazhi", "Kollidam"],
     "villages": ["Poompuhar", "Tharangambadi", "Vaitheeswarankoil", "Pazhaiyar", "Thirukadaiyur"]},
    {"name": "Nagapattinam", "name_ta": "நாகப்பட்டினம்", "region": "Cauvery Delta Coastal", "is_coastal": True, "is_delta": True, "is_hill": False,
     "taluks": ["Nagapattinam", "Kilvelur", "Thirukkuvalai", "Vedaranyam"],
     "blocks": ["Nagapattinam", "Kilvelur", "Keelaiyur", "Thirumarugal", "Thalainayar", "Vedaranyam"],
     "villages": ["Velankanni", "Kodiyakarai", "Akkaraipettai", "Sikkal", "Thopputhurai"]},
    {"name": "Namakkal", "name_ta": "நாமக்கல்", "region": "Western Kongu", "is_coastal": False, "is_delta": False, "is_hill": True,
     "taluks": ["Namakkal", "Rasipuram", "Tiruchengode", "Paramathi Velur", "Sendamangalam", "Kolli Hills", "Kumarapalayam", "Mohanur"],
     "blocks": ["Namakkal", "Erumaipatti", "Mohanur", "Sendamangalam", "Kolli Hills", "Rasipuram", "Vennandur", "Tiruchengode", "Pallipalayam", "Kabilarmalai"],
     "villages": ["Semmedu", "Valappurnadu", "Jedarpalayam", "Mallasamudram", "Puduchatram"]},
    {"name": "Nilgiris", "name_ta": "நீலகிரி", "region": "Western Ghats Hill", "is_coastal": False, "is_delta": False, "is_hill": True,
     "taluks": ["Udhagamandalam", "Coonoor", "Kotagiri", "Gudalur", "Pandalur", "Kundah"],
     "blocks": ["Udhagamandalam", "Coonoor", "Kotagiri", "Gudalur"],
     "villages": ["Masinagudi", "Ithalar", "Sholur", "Ketti", "Nelliyalam"]},
    {"name": "Perambalur", "name_ta": "பெரம்பலூர்", "region": "Central", "is_coastal": False, "is_delta": False, "is_hill": False,
     "taluks": ["Perambalur", "Kunnam", "Alathur", "Veppanthattai"],
     "blocks": ["Perambalur", "Veppanthattai", "Veppur", "Alathur"],
     "villages": ["Kurumbalur", "Arumbavur", "Labbaikudikadu", "Padalur", "Esanai"]},
    {"name": "Pudukkottai", "name_ta": "புதுக்கோட்டை", "region": "Central & Coastal", "is_coastal": True, "is_delta": True, "is_hill": False,
     "taluks": ["Pudukkottai", "Aranthangi", "Alangudi", "Iluppur", "Kulathur", "Thirumayam", "Gandarvakottai", "Manamelkudi", "Avudaiyarkoil", "Karambakudi"],
     "blocks": ["Pudukkottai", "Thiruvarankulam", "Aranthangi", "Manamelkudi", "Avudaiyarkoil", "Annavasal", "Viralimalai", "Thirumayam", "Arimalam"],
     "villages": ["Jegathapattinam", "Kottaipattinam", "Viralimalai", "Sittannavasal", "Keeranur"]},
    {"name": "Ramanathapuram", "name_ta": "இராமநாதபுரம்", "region": "Southern Coastal", "is_coastal": True, "is_delta": False, "is_hill": False,
     "taluks": ["Ramanathapuram", "Paramakudi", "Rameswaram", "Tiruvadanai", "Mudukulathur", "Kamuthi", "Kadaladi", "Kilakarai", "Rajasingamangalam"],
     "blocks": ["Ramanathapuram", "Mandapam", "Thiruppullani", "Paramakudi", "Bogalur", "Mudukulathur", "Kamuthi", "Kadaladi", "Tiruvadanai", "R.S.Mangalam"],
     "villages": ["Pamban", "Dhanushkodi", "Mandapam", "Erwadi", "Devipattinam"]},
    {"name": "Ranipet", "name_ta": "இராணிப்பேட்டை", "region": "Northern", "is_coastal": False, "is_delta": False, "is_hill": False,
     "taluks": ["Ranipet", "Walajah", "Arcot", "Arakkonam", "Nemili", "Sholinghur"],
     "blocks": ["Walajah", "Arcot", "Timiri", "Arakkonam", "Nemili", "Kaveripakkam", "Sholinghur"],
     "villages": ["Kaveripakkam", "Kalavai", "Melvisharam", "Ammoor", "Panapakkam"]},
    {"name": "Salem", "name_ta": "சேலம்", "region": "Western", "is_coastal": False, "is_delta": False, "is_hill": True,
     "taluks": ["Salem", "Salem South", "Salem West", "Attur", "Mettur", "Omalur", "Sankari", "Edappadi", "Yercaud", "Gangavalli", "Vazhapadi", "Kadayampatti"],
     "blocks": ["Salem", "Veerapandi", "Panamarathupatti", "Ayothiyapattinam", "Vazhapadi", "Attur", "Thalaivasal", "Omalur", "Mecheri", "Nangavalli", "Yercaud"],
     "villages": ["Tharamangalam", "Mecheri", "Nagalur", "kolathur", "Belur"]},
    {"name": "Sivaganga", "name_ta": "சிவகங்கை", "region": "Southern", "is_coastal": False, "is_delta": False, "is_hill": False,
     "taluks": ["Sivaganga", "Karaikudi", "Devakottai", "Manamadurai", "Ilayangudi", "Thiruppuvanam", "Tirupathur", "Singampunari", "Kalayarkoil"],
     "blocks": ["Sivaganga", "Kalayarkoil", "Manamadurai", "Thiruppuvanam", "Ilayangudi", "Devakottai", "Kannangudi", "Sakkottai", "Kallal", "Singampunari"],
     "villages": ["Keezhadi", "Kanadukathan", "Pillaiyarpatti", "Nattarasankottai", "Salaigramam"]},
    {"name": "Tenkasi", "name_ta": "தென்காசி", "region": "Southern Western Ghats", "is_coastal": False, "is_delta": False, "is_hill": False,
     "taluks": ["Tenkasi", "Sankarankovil", "Sengottai", "Kadayanallur", "Sivagiri", "Alangulam", "Veerakeralampudur", "Thiruvengadam"],
     "blocks": ["Tenkasi", "Sengottai", "Kadayanallur", "Keelapavoor", "Alangulam", "Sankarankovil", "Melaneelithanallur", "Kuruvikulam", "Vasudevanallur"],
     "villages": ["Courtallam", "Pavoorchatram", "Panpoli", "Puliyangudi", "Surandai"]},
    {"name": "Thanjavur", "name_ta": "தஞ்சாவூர்", "region": "Cauvery Delta", "is_coastal": True, "is_delta": True, "is_hill": False,
     "taluks": ["Thanjavur", "Kumbakonam", "Pattukkottai", "Orathanadu", "Thiruvaiyaru", "Papanasam", "Peravurani", "Thiruvidaimarudur", "Budalur"],
     "blocks": ["Thanjavur", "Budalur", "Thiruvaiyaru", "Orathanadu", "Thiruvonam", "Kumbakonam", "Thiruvidaimarudur", "Papanasam", "Ammapettai", "Pattukkottai", "Sethubavachatram"],
     "villages": ["Swamimalai", "Darasuram", "Mallipattinam", "Vallam", "Adirampattinam"]},
    {"name": "Theni", "name_ta": "தேனி", "region": "Southern Western Ghats", "is_coastal": False, "is_delta": False, "is_hill": True,
     "taluks": ["Theni", "Periyakulam", "Bodinayakanur", "Uthamapalayam", "Andipatti"],
     "blocks": ["Theni", "Periyakulam", "Bodinayakanur", "Chinnamanur", "Uthamapalayam", "Cumbum", "Andipatti", "K.Mayiladumparai"],
     "villages": ["Cumbum", "Gudalur", "Meghamalai", "Kombai", "Vaigai Dam"]},
    {"name": "Thoothukudi", "name_ta": "தூத்துக்குடி", "region": "Southern Coastal", "is_coastal": True, "is_delta": False, "is_hill": False,
     "taluks": ["Thoothukudi", "Kovilpatti", "Tiruchendur", "Srivaikuntam", "Sathankulam", "Vilathikulam", "Ettayapuram", "Ottapidaram", "Eral", "Kayathar"],
     "blocks": ["Thoothukudi", "Pudukottai", "Srivaikuntam", "Alwarthirunagari", "Tiruchendur", "Udangudi", "Sathankulam", "Kovilpatti", "Kayathar", "Vilathikulam", "Ottapidaram"],
     "villages": ["Kulasekarapattinam", "Panchalankurichi", "Manapad", "Vembar", "Kazhugumalai"]},
    {"name": "Tiruchirappalli", "name_ta": "திருச்சிராப்பள்ளி", "region": "Central Cauvery", "is_coastal": False, "is_delta": True, "is_hill": False,
     "taluks": ["Tiruchirappalli East", "Tiruchirappalli West", "Srirangam", "Lalgudi", "Manapparai", "Musiri", "Thuraiyur", "Thottiyam", "Manachanallur", "Marungapuri"],
     "blocks": ["Andanallur", "Manikandam", "Thiruverumbur", "Lalgudi", "Pullambadi", "Manachanallur", "Musiri", "Thottiyam", "Thuraiyur", "Uppiliyapuram", "Manapparai"],
     "villages": ["Samayapuram", "Kallakudi", "Pachamalai", "Vayalur", "Siruganur"]},
    {"name": "Tirunelveli", "name_ta": "திருநெல்வேலி", "region": "Southern Tamirabarani", "is_coastal": True, "is_delta": False, "is_hill": False,
     "taluks": ["Tirunelveli", "Palayamkottai", "Ambasamudram", "Cheranmahadevi", "Nanguneri", "Radhapuram", "Tisayanvilai", "Manur"],
     "blocks": ["Palayamkottai", "Manur", "Cheranmahadevi", "Kalakadu", "Pappakudi", "Ambasamudram", "Nanguneri", "Valliyoor", "Radhapuram"],
     "villages": ["Uvari", "Koodankulam", "Kallidaikurichi", "Gangaikondan", "Kalakadu"]},
    {"name": "Tirupathur", "name_ta": "திருப்பத்தூர்", "region": "Northern", "is_coastal": False, "is_delta": False, "is_hill": True,
     "taluks": ["Tirupathur", "Vaniyambadi", "Ambur", "Natrampalli"],
     "blocks": ["Tirupathur", "Kandili", "Jolarpet", "Natrampalli", "Alangayam", "Madhanur"],
     "villages": ["Yelagiri Hills", "Jolarpet", "Alangayam", "Koratti", "udayendiram"]},
    {"name": "Tiruppur", "name_ta": "திருப்பூர்", "region": "Western Kongu", "is_coastal": False, "is_delta": False, "is_hill": False,
     "taluks": ["Tiruppur North", "Tiruppur South", "Avinashi", "Palladam", "Dharapuram", "Kangeyam", "Udumalaipettai", "Madathukulam", "Uthukuli"],
     "blocks": ["Tiruppur", "Avinashi", "Uthukuli", "Palladam", "Pongalur", "Kangeyam", "Vellakoil", "Dharapuram", "Mulanur", "Udumalaipettai", "Madathukulam"],
     "villages": ["Sivanmalai", "Perumanallur", "Amaravathi", "Kundadam", "Koduvai"]},
    {"name": "Tiruvallur", "name_ta": "திருவள்ளூர்", "region": "Northern Coastal", "is_coastal": True, "is_delta": False, "is_hill": False,
     "taluks": ["Tiruvallur", "Avadi", "Poonamallee", "Ponneri", "Gummidipoondi", "Tiruttani", "Uthukottai", "Pallipattu", "R.K.Pet"],
     "blocks": ["Tiruvallur", "Kadambathur", "Poondi", "Ellapuram", "Poonamallee", "Minjur", "Sholavaram", "Gummidipoondi", "Tiruttani", "Thiruvalangadu"],
     "villages": ["Pulicat (Pazhaverkadu)", "Minjur", "Thiruvalangadu", "Arani", "Periyapalayam"]},
    {"name": "Tiruvannamalai", "name_ta": "திருவண்ணாமலை", "region": "North Central", "is_coastal": False, "is_delta": False, "is_hill": True,
     "taluks": ["Tiruvannamalai", "Arani", "Cheyyar", "Vandavasi", "Polur", "Chengam", "Thandrampattu", "Kalasapakkam", "Kilpennathur", "Jamunamarathur"],
     "blocks": ["Tiruvannamalai", "Kilpennathur", "Thurinjapuram", "Chengam", "Thandrampattu", "Polur", "Kalasapakkam", "Javadhu Hills", "Arani", "Cheyyar", "Vandavasi"],
     "villages": ["Jamunamarathur", "Sathanur", "Devikapuram", "Padavedu", "Vettavalam"]},
    {"name": "Tiruvarur", "name_ta": "திருவாரூர்", "region": "Cauvery Delta Coastal", "is_coastal": True, "is_delta": True, "is_hill": False,
     "taluks": ["Tiruvarur", "Mannargudi", "Thiruthuraipoondi", "Nannilam", "Needamangalam", "Kodavasal", "Valangaiman", "Koothanallur"],
     "blocks": ["Tiruvarur", "Mannargudi", "Kottur", "Needamangalam", "Thiruthuraipoondi", "Muthupet", "Nannilam", "Kodavasal", "Koradacheri", "Valangaiman"],
     "villages": ["Muthupet", "Vaduvoor", "Alangudi", "Thirukannamangai", "Peralam"]},
    {"name": "Vellore", "name_ta": "வேலூர்", "region": "Northern", "is_coastal": False, "is_delta": False, "is_hill": False,
     "taluks": ["Vellore", "Katpadi", "Gudiyatham", "Pernambut", "Anaicut", "K.V.Kuppam"],
     "blocks": ["Vellore", "Kaniyambadi", "Anaicut", "Katpadi", "K.V.Kuppam", "Gudiyatham", "Pernambut"],
     "villages": ["virinjipuram", "Pallikonda", "Odugathur", "Thiruvalam", "Melpadi"]},
    {"name": "Viluppuram", "name_ta": "விழுப்புரம்", "region": "North Coastal", "is_coastal": True, "is_delta": False, "is_hill": False,
     "taluks": ["Viluppuram", "Tindivanam", "Gingee", "Vanur", "Vikravandi", "Marakkanam", "Kandachipuram", "Thiruvennainallur", "Melmalaiyanur"],
     "blocks": ["Koliyanur", "Kandamangalam", "Vikravandi", "Kanai", "Olakkur", "Marakkanam", "Vanur", "Gingee", "Vallam", "Melmalaiyanur"],
     "villages": ["Marakkanam", "Kottakuppam", "Auroville / Irumbai", "Mailam", "Ananthapuram"]},
    {"name": "Virudhunagar", "name_ta": "விருதுநகர்", "region": "Southern", "is_coastal": False, "is_delta": False, "is_hill": False,
     "taluks": ["Virudhunagar", "Sivakasi", "Srivilliputhur", "Rajapalayam", "Aruppukkottai", "Sattur", "Tiruchuli", "Kariapatti", "Watrap", "Vembakottai"],
     "blocks": ["Virudhunagar", "Aruppukkottai", "Kariapatti", "Tiruchuli", "Narikudi", "Rajapalayam", "Srivilliputhur", "Watrap", "Sivakasi", "Vembakottai", "Sattur"],
     "villages": ["Mamsapuram", "Thiruthangal", "Thayilpatti", "Mallankinaru", "Krishnankoil"]},
]

OFFICIAL_SOURCES = [
    {
        "name": "Tamil Nadu Government Official Schemes Portal",
        "base_url": "https://www.tn.gov.in/schemes.php",
        "department": "Public & Information Technology Department, Govt. of Tamil Nadu",
        "ingestion_method": "Permitted HTML Scraper (Requests/BS4) + G.O. Cross-Check",
        "robots_compliant": True,
        "health_status": "Healthy",
        "notes": "Master index of Tamil Nadu State Government welfare schemes across departments."
    },
    {
        "name": "MyScheme National Government Schemes Discovery Platform",
        "base_url": "https://www.myscheme.gov.in/",
        "department": "Digital India Corporation, MeitY, Govt. of India",
        "ingestion_method": "Structured Catalog Sync + Permitted Web Parser",
        "robots_compliant": True,
        "health_status": "Healthy",
        "notes": "Official Central and State scheme repository."
    },
    {
        "name": "TNAGRISNET - Agriculture & Farmers Welfare Portal",
        "base_url": "https://www.tnagrisnet.tn.gov.in/home/schemes/",
        "department": "Department of Agriculture and Farmers Welfare, Govt. of Tamil Nadu",
        "ingestion_method": "Permitted HTML Scraper + Seasonal Package PDF Parser",
        "robots_compliant": True,
        "health_status": "Healthy",
        "notes": "Official agricultural input subsidies, KAVIADP, and Cauvery Delta packages."
    },
    {
        "name": "TAHDCO Official Portal",
        "base_url": "https://tahdco.com/",
        "department": "Tamil Nadu Adi Dravidar Housing and Development Corporation",
        "ingestion_method": "Permitted Web Scraper + Guideline PDF Extraction",
        "robots_compliant": True,
        "health_status": "Healthy",
        "notes": "SC/SCA/ST economic development, CM-ARISE, Nannilam, and fast-track power schemes."
    },
    {
        "name": "Tamil Nadu Social Welfare & Women Empowerment Department",
        "base_url": "https://tnsocialwelfare.tn.gov.in/",
        "department": "Social Welfare and Women Empowerment Department, Govt. of Tamil Nadu",
        "ingestion_method": "Permitted Web Scraper + Admin Guideline Verification",
        "robots_compliant": True,
        "health_status": "Healthy",
        "notes": "Women empowerment, Pudhumai Penn, Girl Child Protection, marriage & senior welfare."
    },
    {
        "name": "Adi Dravidar and Tribal Welfare Directorate",
        "base_url": "https://tnadw.tn.gov.in/",
        "department": "Adi Dravidar and Tribal Welfare Department, Govt. of Tamil Nadu",
        "ingestion_method": "Permitted HTML Scraper + Scholarship Circular PDF",
        "robots_compliant": True,
        "health_status": "Healthy",
        "notes": "Post-matric SC/ST scholarships, hostels, and tribal livelihood programmes."
    },
    {
        "name": "Open Government Data (OGD) Platform India",
        "base_url": "https://data.gov.in/",
        "department": "National Informatics Centre (NIC), Govt. of India",
        "ingestion_method": "Official OGD REST API / Structured CSV & JSON Datasets",
        "robots_compliant": True,
        "health_status": "Healthy",
        "notes": "Open API and CSV downloads for district welfare indicators and scheme metadata."
    },
    {
        "name": "Tamil Nadu Stationery and Printing / Official e-Gazette",
        "base_url": "https://www.stationeryprinting.tn.gov.in/",
        "department": "Directorate of Stationery and Printing, Govt. of Tamil Nadu",
        "ingestion_method": "Gazette PDF Extraction + OCR Pipeline",
        "robots_compliant": True,
        "health_status": "Healthy",
        "notes": "Authentic Tamil Nadu Government Gazette publications and statutory notifications."
    }
]

SAMPLE_PROFILES = [
    {
        "profile_key": "delta_paddy_farmer_family",
        "label_en": "Murugan S. — Rural Small Paddy Farmer Family (Thanjavur)",
        "label_ta": "முருகன் ச. — காவிரி டெல்டா சிறு நெல் விவசாயக் குடும்பம் (தஞ்சாவூர்)",
        "profile": {
            "age": 44,
            "gender": "Male",
            "marital_status": "Married",
            "annual_family_income": 96000,
            "social_category": "MBC",
            "is_differently_abled": False,
            "disability_percentage": 0,
            "district": "Thanjavur",
            "taluk": "Orathanadu",
            "block": "Orathanadu",
            "village": "Vallam",
            "residence_type": "Rural",
            "occupation": "Farmer / Cultivator",
            "employment_status": "Self-Employed",
            "education_level": "Secondary (10th)",
            "is_government_school_student": False,
            "is_first_generation_graduate": False,
            "family_size": 5,
            "ration_card_type": "PHH",
            "is_farmer": True,
            "land_ownership": "Small/Marginal Farmer",
            "land_area_acres": 2.2,
            "crop_type": "Paddy",
            "has_livestock_or_fisheries": True,
            "housing_status": "Kutcha/Hut",
            "is_pregnant_or_lactating": False,
            "is_widow_or_destitute": False,
            "has_girl_child": True,
            "has_bank_account": True,
            "interests_notes": "Paddy cultivation, drip irrigation, concrete house construction, college scholarship for daughter, pension for elderly mother"
        },
        "family_members": [
            {"member_name": "Selvi M.", "relationship": "Spouse", "age": 38, "gender": "Female", "marital_status": "Married", "occupation": "Homemaker / SHG Member", "employment_status": "Self-Employed", "education_level": "Middle School (8th)", "is_differently_abled": False, "disability_percentage": 0, "is_farmer": True, "is_pregnant_or_lactating": False, "is_government_school_student": False},
            {"member_name": "Kavitha M.", "relationship": "Daughter", "age": 19, "gender": "Female", "marital_status": "Single", "occupation": "Student", "employment_status": "Student", "education_level": "Higher Secondary (12th)", "is_differently_abled": False, "disability_percentage": 0, "is_farmer": False, "is_pregnant_or_lactating": False, "is_government_school_student": True},
            {"member_name": "Arun M.", "relationship": "Son", "age": 10, "gender": "Male", "marital_status": "Single", "occupation": "Student", "employment_status": "Student", "education_level": "Primary School", "is_differently_abled": False, "disability_percentage": 0, "is_farmer": False, "is_pregnant_or_lactating": False, "is_government_school_student": True},
            {"member_name": "Pechiyammal S.", "relationship": "Mother", "age": 67, "gender": "Female", "marital_status": "Widowed", "occupation": "Senior Citizen", "employment_status": "Unemployed", "education_level": "No Formal Education", "is_differently_abled": False, "disability_percentage": 0, "is_farmer": False, "is_pregnant_or_lactating": False, "is_government_school_student": False}
        ]
    },
    {
        "profile_key": "rural_sc_woman_entrepreneur",
        "label_en": "Lakshmi R. — Rural Landless Woman & Aspiring Entrepreneur (Viluppuram)",
        "label_ta": "லட்சுமி இரா. — கிராமப்புற மகளிர் மற்றும் சுயதொழில் முனைவோர் (விழுப்புரம்)",
        "profile": {
            "age": 32,
            "gender": "Female",
            "marital_status": "Widowed",
            "annual_family_income": 68000,
            "social_category": "SC",
            "is_differently_abled": False,
            "disability_percentage": 0,
            "district": "Viluppuram",
            "taluk": "Gingee",
            "block": "Gingee",
            "village": "Ananthapuram",
            "residence_type": "Rural",
            "occupation": "Tailor / Weaver",
            "employment_status": "Self-Employed",
            "education_level": "Higher Secondary (12th)",
            "is_government_school_student": True,
            "is_first_generation_graduate": False,
            "family_size": 3,
            "ration_card_type": "PHH",
            "is_farmer": False,
            "land_ownership": "Landless",
            "land_area_acres": 0.0,
            "crop_type": "",
            "has_livestock_or_fisheries": True,
            "housing_status": "Kutcha/Hut",
            "is_pregnant_or_lactating": False,
            "is_widow_or_destitute": True,
            "has_girl_child": True,
            "has_bank_account": True,
            "interests_notes": "Tailoring unit, TAHDCO subsidy, land purchase, widow pension, goat rearing, girl child deposit"
        },
        "family_members": [
            {"member_name": "Divya R.", "relationship": "Daughter", "age": 2, "gender": "Female", "marital_status": "Single", "occupation": "Child", "employment_status": "Unemployed", "education_level": "Pre-School", "is_differently_abled": False, "disability_percentage": 0, "is_farmer": False, "is_pregnant_or_lactating": False, "is_government_school_student": False},
            {"member_name": "Meena R.", "relationship": "Daughter", "age": 13, "gender": "Female", "marital_status": "Single", "occupation": "Student", "employment_status": "Student", "education_level": "Middle School (8th)", "is_differently_abled": False, "disability_percentage": 0, "is_farmer": False, "is_pregnant_or_lactating": False, "is_government_school_student": True}
        ]
    },
    {
        "profile_key": "unemployed_engineering_graduate",
        "label_en": "Karthikeyan P. — Unemployed First-Gen Engineering Graduate (Salem)",
        "label_ta": "கார்த்திகேயன் ப. — வேலைவாய்ப்பற்ற முதல் தலைமுறை பொறியியல் பட்டதாரி (சேலம்)",
        "profile": {
            "age": 24,
            "gender": "Male",
            "marital_status": "Single",
            "annual_family_income": 140000,
            "social_category": "BC",
            "is_differently_abled": True,
            "disability_percentage": 55,
            "district": "Salem",
            "taluk": "Omalur",
            "block": "Omalur",
            "village": "Tharamangalam",
            "residence_type": "Rural",
            "occupation": "Unemployed Graduate",
            "employment_status": "Unemployed",
            "education_level": "Graduate",
            "is_government_school_student": True,
            "is_first_generation_graduate": True,
            "family_size": 4,
            "ration_card_type": "PHH",
            "is_farmer": False,
            "land_ownership": "Landless",
            "land_area_acres": 0.0,
            "crop_type": "",
            "has_livestock_or_fisheries": False,
            "housing_status": "Tiled/Semi-Pucca",
            "is_pregnant_or_lactating": False,
            "is_widow_or_destitute": False,
            "has_girl_child": False,
            "has_bank_account": True,
            "interests_notes": "Skill development, startup business loan, disability scooter and maintenance allowance, UPSC coaching"
        },
        "family_members": [
            {"member_name": "Palanisamy K.", "relationship": "Father", "age": 62, "gender": "Male", "marital_status": "Married", "occupation": "Daily Wage Worker", "employment_status": "Unemployed", "education_level": "Primary School", "is_differently_abled": False, "disability_percentage": 0, "is_farmer": False, "is_pregnant_or_lactating": False, "is_government_school_student": False}
        ]
    },
    {
        "profile_key": "coastal_fisherman_household",
        "label_en": "Jesudass A. — Coastal Marine Fisherman Household (Ramanathapuram)",
        "label_ta": "ஜேசுதாஸ் அ. — கடலோர மீனவக் குடும்பம் (இராமநாதபுரம்)",
        "profile": {
            "age": 39,
            "gender": "Male",
            "marital_status": "Married",
            "annual_family_income": 110000,
            "social_category": "BC",
            "is_differently_abled": False,
            "disability_percentage": 0,
            "district": "Ramanathapuram",
            "taluk": "Rameswaram",
            "block": "Mandapam",
            "village": "Pamban",
            "residence_type": "Rural",
            "occupation": "Fisherman / Fisheries",
            "employment_status": "Self-Employed",
            "education_level": "Middle School (8th)",
            "is_government_school_student": False,
            "is_first_generation_graduate": False,
            "family_size": 4,
            "ration_card_type": "PHH",
            "is_farmer": False,
            "land_ownership": "Landless",
            "land_area_acres": 0.0,
            "crop_type": "",
            "has_livestock_or_fisheries": True,
            "housing_status": "Kutcha/Hut",
            "is_pregnant_or_lactating": False,
            "is_widow_or_destitute": False,
            "has_girl_child": False,
            "has_bank_account": True,
            "interests_notes": "Marine fishing ban relief, fish vending ice-box two-wheeler, health insurance, pregnant spouse maternity benefit"
        },
        "family_members": [
            {"member_name": "Mary Stella J.", "relationship": "Spouse", "age": 29, "gender": "Female", "marital_status": "Married", "occupation": "Fish Vendor / Homemaker", "employment_status": "Self-Employed", "education_level": "Secondary (10th)", "is_differently_abled": False, "disability_percentage": 0, "is_farmer": False, "is_pregnant_or_lactating": True, "is_government_school_student": False}
        ]
    },
    {
        "profile_key": "nilgiris_tribal_grower",
        "label_en": "Bomman M. — Tribal Hill Horticulturist Family (Nilgiris)",
        "label_ta": "பொம்மன் ம. — நீலகிரி பழங்குடியின மலைத் தோட்ட விவசாயக் குடும்பம் (நீலகிரி)",
        "profile": {
            "age": 36,
            "gender": "Male",
            "marital_status": "Married",
            "annual_family_income": 88000,
            "social_category": "ST",
            "is_differently_abled": False,
            "disability_percentage": 0,
            "district": "Nilgiris",
            "taluk": "Kotagiri",
            "block": "Kotagiri",
            "village": "Sholur",
            "residence_type": "Rural",
            "occupation": "Farmer / Cultivator",
            "employment_status": "Self-Employed",
            "education_level": "Secondary (10th)",
            "is_government_school_student": False,
            "is_first_generation_graduate": False,
            "family_size": 4,
            "ration_card_type": "AAY",
            "is_farmer": True,
            "land_ownership": "Small/Marginal Farmer",
            "land_area_acres": 1.5,
            "crop_type": "Spices & Tea",
            "has_livestock_or_fisheries": False,
            "housing_status": "Kutcha/Hut",
            "is_pregnant_or_lactating": False,
            "is_widow_or_destitute": False,
            "has_girl_child": False,
            "has_bank_account": True,
            "interests_notes": "Tribal welfare grant, hill area HADP horticulture, drip irrigation, son higher education"
        },
        "family_members": [
            {"member_name": "Surya B.", "relationship": "Son", "age": 18, "gender": "Male", "marital_status": "Single", "occupation": "Student", "employment_status": "Student", "education_level": "Higher Secondary (12th)", "is_differently_abled": False, "disability_percentage": 0, "is_farmer": False, "is_pregnant_or_lactating": False, "is_government_school_student": True}
        ]
    },
    {
        "profile_key": "urban_artisan_chennai",
        "label_en": "Fathima Begum — Urban Tailor & EWS Rented Household (Chennai)",
        "label_ta": "பாத்திமா பேகம் — நகர்ப்புற தையல் கலைஞர் குடும்பம் (சென்னை)",
        "profile": {
            "age": 34,
            "gender": "Female",
            "marital_status": "Married",
            "annual_family_income": 150000,
            "social_category": "BCM",
            "is_differently_abled": False,
            "disability_percentage": 0,
            "district": "Chennai",
            "taluk": "Perambur",
            "block": "Thiru-Vi-Ka Nagar Zone",
            "village": "kolathur",
            "residence_type": "Urban",
            "occupation": "Tailor / Weaver",
            "employment_status": "Self-Employed",
            "education_level": "Higher Secondary (12th)",
            "is_government_school_student": False,
            "is_first_generation_graduate": False,
            "family_size": 4,
            "ration_card_type": "PHH",
            "is_farmer": False,
            "land_ownership": "Landless",
            "land_area_acres": 0.0,
            "crop_type": "",
            "has_livestock_or_fisheries": False,
            "housing_status": "Rented",
            "is_pregnant_or_lactating": False,
            "is_widow_or_destitute": False,
            "has_girl_child": True,
            "has_bank_account": True,
            "interests_notes": "Urban housing PMAY-U, minority business loan TAMCO, Vishwakarma tailor kit, Magalir Urimai Thogai"
        },
        "family_members": [
            {"member_name": "Afrin F.", "relationship": "Daughter", "age": 18, "gender": "Female", "marital_status": "Single", "occupation": "Student", "employment_status": "Student", "education_level": "Higher Secondary (12th)", "is_differently_abled": False, "disability_percentage": 0, "is_farmer": False, "is_pregnant_or_lactating": False, "is_government_school_student": True}
        ]
    }
]


def main():
    all_schemes = SCHEMES_PART_1 + SCHEMES_PART_2
    assert len(TN_38_DISTRICTS) == 38, f"Expected 38 TN districts, got {len(TN_38_DISTRICTS)}"
    assert len(all_schemes) >= 65, f"Expected >=65 schemes, got {len(all_schemes)}"

    (DATA_DIR / "tn_districts.json").write_text(
        json.dumps(TN_38_DISTRICTS, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (DATA_DIR / "verified_schemes.json").write_text(
        json.dumps(all_schemes, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (DATA_DIR / "official_sources.json").write_text(
        json.dumps(OFFICIAL_SOURCES, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (DATA_DIR / "sample_profiles.json").write_text(
        json.dumps(SAMPLE_PROFILES, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    categories = {}
    for s in all_schemes:
        categories[s["category"]] = categories.get(s["category"], 0) + 1

    print(f"Generated {len(TN_38_DISTRICTS)} Tamil Nadu districts.")
    print(f"Generated {len(all_schemes)} verified schemes across {len(categories)} categories:")
    for cat, count in sorted(categories.items()):
        print(f"  - {cat}: {count}")
    print(f"Generated {len(OFFICIAL_SOURCES)} official government sources and {len(SAMPLE_PROFILES)} sample household profiles.")


if __name__ == "__main__":
    main()
