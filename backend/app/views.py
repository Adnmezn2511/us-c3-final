from django.http import JsonResponse, HttpResponseBadRequest
from rest_framework.response import Response
from rest_framework import status
from rest_framework.decorators import api_view
from django.http import JsonResponse, HttpResponse, Http404, FileResponse
from django.conf import settings
import json
import plotly.express as px
import os
from django.shortcuts import render
import os
from django.conf import settings
from .itRWR_controller import run_itRWR, run_itRWR_multipatient
from .utils.multixrank_config import generate_config
from .utils.network_utils import *


from time import perf_counter
from datetime import timedelta
import shutil

### section bricolage - on voudrait pouvoir utliser different sample




current_dir = os.path.dirname(os.path.abspath(__file__))
program_dir = os.path.dirname(current_dir)

input_dir = os.path.join(program_dir, "samples")
output_dir = ""
result_dir = os.path.join(input_dir, "result")

current_zip_dir = os.path.join(settings.BASE_DIR, "samples/current_zip")
input_zip_path = os.path.join(current_zip_dir, "input.zip")
log_zip_dir = os.path.join(input_dir, 'log_zip')

def test_itRWR(request):
    """
    Vue pour exécuter l'algorithme itRWR avec certains arguments et afficher un resultat.
    """ 

    start_time = perf_counter()
    liste_seeds = ["GAS2L3", "ABCC9", "AKAP2"]
    nb_nodes_per_layer = 10
    nb_iterations = 1
    restart = 0.1
    user = "leo"
    title = "Titre"

    

    res_fig = run_itRWR(log_zip_dir, input_zip_path, result_dir, liste_seeds, nb_iterations, nb_nodes_per_layer, restart, user, title)

    end_time = perf_counter()

    print("elapsed time: ", timedelta(seconds=end_time-start_time))
    
    res_fig.show(config={'responsive': True})

    # fait rater res_fig.show():
    if os.path.exists(result_dir):
        try:
            shutil.rmtree(result_dir)
            print(f"Dossier result_dir supprimé : {result_dir}")
        except Exception as e:
            print(f"Erreur lors de la suppression de result_dir : {e}")
    
    return JsonResponse({"status": "itRWR executed successfully"})


def multiplex_list(request):
    """
    Vue renvoyant la liste des noms des multiplex disponibles.
    """
    multiplexes = list_multiplex_networks(current_zip_dir)
    return JsonResponse({'multiplexes': multiplexes})

def layers_list(request, multiplex_name):
    """
    Vue renvoyant la liste des couches disponibles pour un multiplex donné.
    """

    layers = list_layers(current_zip_dir, multiplex_name)
    return JsonResponse({'layers': layers})

def unique_nodes(request, multiplex_name, layer_name):
    """
    Vue renvoyant la liste des nœuds uniques présents dans la couche spécifiée.
    """
    nodes = list_unique_nodes(current_zip_dir, multiplex_name, layer_name)
    return JsonResponse({'nodes': nodes})

@api_view(["POST"])
def upload_zip(request):
    """
    Upload un zip, vers un chemin zip_path 
    arg: un ficher .zip
    return un status selon la reussite
    """
    # Vérifier si un fichier est présent dans la requête
    if 'file' not in request.FILES:
        return JsonResponse({"error": "A file is required"}, status=400)
    
    zip_file = request.FILES['file']

    # Vérifier si le fichier est bien un ZIP
    if not zip_file.name.endswith(".zip"):
        return JsonResponse({"error": "Only ZIP files are allowed"}, status=400)

    # Définir le chemin de destination (racine du projet)
    new_filename = "input.zip"
    destination_path = os.path.join(current_zip_dir, new_filename)

    # Sauvegarder le fichier à la racine du projet
    with open(destination_path, "wb") as f:
        f.write(zip_file.read())

    # Répondre avec un code 200 (OK)
    return JsonResponse({"message": "File uploaded successfully"}, status=200)

@api_view(["POST"])
def upload_seed(request):
    """
    Upload un fichier en .TSV de seeds, vers le chemin seeds_path
    args: un fichier .TSV contenant les seeds
    return: un status selon la reussite
    """
    # Vérifier si un fichier est présent dans la requête
    if 'file' not in request.FILES:
        return JsonResponse({"error": "A file is required"}, status=400)
    
    seed_file = request.FILES['file']

    # Vérifier si le fichier est bien un TSV
    if not seed_file.name.endswith((".tsv", ".txt")):
        return JsonResponse({"error": "Only TSV and TXT files are allowed"}, status=400)

    # Définir le chemin de destination (racine du projet)
    new_filename = "seeds.tsv"
    seeds_path = os.path.join(current_zip_dir, new_filename)

    # Sauvegarder le fichier à la racine du projet
    with open(seeds_path, "wb") as f:
        f.write(seed_file.read())

    # Répondre avec un code 200 (OK)
    return JsonResponse({"message": "Seed file uploaded successfully"}, status=200)

@api_view(["POST"])
def getGraph(request):
    """
    Prends des arguments, lance le itRWR et renvoie le graphe resultant
    liste_seeds : liste des seeds [str]
    steps : nombre d'iterations int
    top : nombre de noeuds par couche int
    restart : restart probabilite de depart float
    user : user str
    title : title str
    """ 
    data = request.data
    liste_seeds = data.get("seeds", [""])
    nb_iterations = data.get("steps", 1)
    nb_nodes_per_layer = data.get("top", 10)
    restart = data.get("restart", 0.7)
    user = data.get("user", "user")
    title = data.get("title", "title")
    
    sample_name = "0" # sample_name = "0" = data.get("sample_name", "")
    
    try:
        nb_iterations = int(nb_iterations)
        nb_nodes_per_layer = int(nb_nodes_per_layer)
        restart = float(restart)
    except ValueError:
        return Response({"error": "Invalid parameters"}, status=400)
    
    # Run the itRWR algorithm and set the result to an interactive graph figure for plotly
    fig = run_itRWR(log_zip_dir, input_zip_path, result_dir, liste_seeds, nb_iterations, nb_nodes_per_layer, restart, user, title)

    print("Done !")

    return Response(fig.to_dict())
    
@api_view(['GET'])
def test_api(request):
    return Response({"test" : "Hello from Django!"})

@api_view(['POST'])
def getMultipatientGraph(request):
    """
    Prends des arguments, lance le itRWR sur plusieurs patients avec toutes leurs seeds et renvoie les graphes resultants
    dico_patient_seeds : dictionnaire patient -> liste de seeds {str: [str]}
    steps : nombre d'iterations int
    top : nombre de noeuds par couche int
    restart : restart probabilite de depart float
    user : user str
    """ 
    data = request.data
    dico_patient_seeds = data.get("dico_patient_seeds", {})
    nb_iterations = data.get("steps", 5)
    nb_nodes_per_layer = data.get("top", 10)
    restart = data.get("restart", 0.7)
    user = data.get("user", "user")
    
    try:
        nb_iterations = int(nb_iterations)
        nb_nodes_per_layer = int(nb_nodes_per_layer)
        restart = float(restart)
    except ValueError:
        return Response({"error": "Invalid parameters"}, status=400)
    
    # Run the itRWR algorithm and set the result to an interactive graph figure for plotly
    try:
        figs = run_itRWR_multipatient(log_zip_dir, input_zip_path, result_dir, dico_patient_seeds, nb_iterations, nb_nodes_per_layer, restart, user)
    except ValueError as exc:
        return Response({"error": str(exc)}, status=400)

    print("Done !")

    return Response([fig.to_dict() for fig in figs.values()])

def download_zip(request, id):

    if not os.path.exists(log_zip_dir):
        raise Http404("Le dossier de fichiers n'existe pas")

    # Cherche le fichier contenant #id.zip
    matched_file = None
    for filename in os.listdir(log_zip_dir):
        if filename.endswith(f"#{id}.zip"):
            matched_file = filename
            break

    if not matched_file:
        raise Http404("Le fichier ZIP correspondant n'a pas été trouvé")

    zip_path = os.path.join(log_zip_dir, matched_file)

    # Ouvre et renvoie le fichier
    try:
        response = FileResponse(open(zip_path, 'rb'))
        response['Content-Type'] = 'application/zip'
        response['Content-Disposition'] = f'attachment; filename="{matched_file}"'
        return response
    except IOError:
        raise Http404("Erreur lors de l'accès au fichier ZIP")
