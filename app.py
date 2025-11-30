import os
from flask import Flask, render_template, request, redirect, url_for
from werkzeug.utils import secure_filename
from PIL import Image
import torch
import torchvision.transforms as transforms
from model import MushroomCNN
SPECIES_NAMES = [
    "Fomes fomentarius",
    "Amanita citrina",
    "Amanita pantherina",
    "Amanita rubescens",
    "Amanita muscaria",
    "Armillaria borealis",
    "Imleria badia",
    "Leccinum versipelle",
    "Suillus granulatus",
    "Suillus luteus",
    "Leccinum aurantiacum",
    "Leccinum scabrum",
    "Leccinum albostipitatum",
    "Suillus grevillei",
    "Calocera viscosa",
    "Inonotus obliquus",
    "Chlorociboria aeruginascens",
    "Cladonia fimbriata",
    "Cladonia stellaris",
    "Artomyces pyxidatus",
    "Clitocybe nebularis",
    "Flammulina velutipes",
    "Coprinus comatus",
    "Coprinellus disseminatus",
    "Coprinellus micaceus",
    "Coprinopsis atramentaria",
    "Crucibulum laeve",
    "Boletus edulis",
    "Boletus reticulatus",
    "Evernia mesomorpha",
    "Hygrophoropsis aurantiaca",
    "Ganoderma applanatum",
    "Cantharellus cibarius",
    "Graphis scripta",
    "Gyromitra esculenta",
    "Gyromitra infula",
    "Gyromitra gigas",
    "Hypholoma lateritium",
    "Hypholoma fasciculare",
    "Hypogymnia physodes",
    "Hericium coralloides",
    "Lactarius deliciosus",
    "Lactarius turpis",
    "Lactarius torminosus",
    "Cetraria islandica",
    "Cladonia rangiferina",
    "Lobaria pulmonaria",
    "Apioperdon pyriforme",
    "Macrolepiota procera",
    "Evernia prunastri",
    "Pseudevernia furfuracea",
    "Mutinus ravenelii",
    "Merulius tremellosus",
    "Nectria cinnabarina",
    "Panellus stipticus",
    "Parmelia sulcata",
    "Paxillus involutus",
    "Peltigera aphthosa",
    "Peltigera praetextata",
    "Phaeophyscia orbicularis",
    "Phallus impudicus",
    "Phellinus igniarius",
    "Phellinus tremulae",
    "Phlebia radiata",
    "Kuehneromyces mutabilis",
    "Pholiota aurivella",
    "Pholiota squarrosa",
    "Physcia adscendens",
    "Lepista nuda",
    "Platismatia glauca",
    "Pleurotus pulmonarius",
    "Pleurotus ostreatus",
    "Sarcomyxa serotina",
    "Bjerkandera adusta",
    "Fomitopsis betulina",
    "Fomitopsis pinicola",
    "Coltricia perennis",
    "Daedaleopsis confragosa",
    "Laetiporus sulphureus",
    "Daedaleopsis tricolor",
    "Cerioporus squamosus",
    "Calycina citrina",
    "Sarcoscypha austriaca",
    "Rhytisma acerinum",
    "Sarcosoma globosum",
    "Schizophyllum commune",
    "Stropharia aeruginosa",
    "Stereum hirsutum",
    "Chondrostereum purpureum",
    "Trametes hirsuta",
    "Trametes ochracea",
    "Trametes versicolor",
    "Trichaptum biforme",
    "Tricholomopsis rutilans",
    "Tremella mesenterica",
    "Urnula craterium",
    "Verpa bohemica",
    "Lycoperdon perlatum",
    "Vulpicida pinastri",
    "Xanthoria parietina",
]
TOXICITY_NAMES = ["Non Toxique", "Toxique"]
LEVEL_NAMES = [
    "Comestible",
    "Comestible avec précautions",
    "Excellent comestible",
    "Légèrement toxique",
    "Mortel",
    "Moyennement toxique",
    "Non comestible",
    "Très toxique",
]
# --- CONFIGURATION ---
UPLOAD_FOLDER = 'static/uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}
N_SPECIES = 100   # mettre le nombre réel de classes espèces
N_LEVELS = 8     # mettre le nombre réel de niveaux de toxicité
MODEL_PATH = 'best_model_gpu.pth'


app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# --- CHARGER LE MODELE ---
device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
model = MushroomCNN(N_SPECIES, N_LEVELS).to(device)
model.load_state_dict(torch.load(MODEL_PATH, map_location=device))
model.eval()

# --- TRANSFORM ---
transform = transforms.Compose([
    transforms.Resize((224,224)),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485,0.456,0.406], std=[0.229,0.224,0.225])
])

# --- UTILS ---
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.',1)[1].lower() in ALLOWED_EXTENSIONS

def predict_image(image_path):
    img = Image.open(image_path).convert('RGB')
    x = transform(img).unsqueeze(0).to(device)
    with torch.no_grad():
        ps, pt, pl = model(x)
        species_idx = ps.argmax(1).item()
        toxicity_idx = pt.argmax(1).item()
        level_idx = pl.argmax(1).item()

    return SPECIES_NAMES[species_idx], TOXICITY_NAMES[toxicity_idx], LEVEL_NAMES[level_idx]

# --- ROUTES ---
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return redirect(request.url)
    file = request.files['file']
    if file.filename == '':
        return redirect(request.url)
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        try:
            species, toxicity, level = predict_image(filepath)
            return render_template('result.html',
                                   filename=filename,
                                   species=species,
                                   toxicity=toxicity,
                                   level=level)
        except:
            return render_template('error.html')
    else:
        return render_template('error.html')

@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return redirect(url_for('static', filename='uploads/' + filename), code=301)

if __name__ == '__main__':
    os.makedirs(UPLOAD_FOLDER, exist_ok=True)
    app.run(debug=True)