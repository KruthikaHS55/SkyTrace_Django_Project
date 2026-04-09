from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.contrib import messages
import json
from .models import LogFile
from django.core.paginator import Paginator

# --- Dummy data (replace with DB queries in production) ---
DUMMY_LOGS = [
    {"id": 1, "qrf": 200, "config": 6, "script": "Array_tests", "count": 3, "status": "success"},
    {"id": 2, "qrf": 200, "config": 6, "script": "FCScanLevelCheck", "count": 2, "status": "success"},
    {"id": 3, "qrf": 200, "config": 6, "script": "ILO_FW_Display", "count": 4, "status": "success"},
    {"id": 4, "qrf": 200, "config": 6, "script": "Reboot_Loop", "count": 9, "status": "warning"},
    {"id": 5, "qrf": 200, "config": 6, "script": "SelectiveBoot", "count": 1, "status": "success"},
    {"id": 6, "qrf": 200, "config": 6, "script": "VMware_Advanced", "count": 2, "status": "success"},
    {"id": 7, "qrf": 200, "config": 6, "script": "VMware_IO", "count": 1, "status": "success"},
    {"id": 8, "qrf": 200, "config": 6, "script": "VMware_Perturbation", "count": 3, "status": "success"},
    {"id": 9, "qrf": 200, "config": 6, "script": "Vol", "count": 5, "status": "success"},
    {"id": 10, "qrf": 400, "config": 7, "script": "Array_tests", "count": 1, "status": "failed"},
    {"id": 11, "qrf": 400, "config": 7, "script": "FCScanLevelCheck", "count": 1, "status": "success"},
    {"id": 12, "qrf": 400, "config": 7, "script": "ILO_FW_Display", "count": 4, "status": "success"},
    {"id": 13, "qrf": 400, "config": 7, "script": "Linux_Hazard", "count": 4, "status": "warning"},
    {"id": 14, "qrf": 400, "config": 7, "script": "Linux_Perturbation", "count": 1, "status": "success"},
    {"id": 15, "qrf": 400, "config": 7, "script": "Reboot_Loop", "count": 5, "status": "failed"},
]

DUMMY_RECENT_ACTIONS = [
    {"icon": "x", "qrf": 999, "type": "Fibre channel config", "color": "danger"},
    {"icon": "x", "qrf": 998, "type": "Fibre channel config", "color": "danger"},
    {"icon": "+", "qrf": 998, "type": "Fibre channel config", "color": "success"},
    {"icon": "edit", "qrf": 999, "type": "Fibre channel config", "color": "warning"},
    {"icon": "edit", "qrf": 400, "type": "Fibre channel config", "color": "warning"},
    {"icon": "edit", "qrf": 200, "type": "Fibre channel config", "color": "warning"},
    {"icon": "edit", "qrf": 800, "type": "Fibre channel config", "color": "warning"},
    {"icon": "x", "qrf": 899, "type": "Fibre channel config", "color": "danger"},
]

DUMMY_CONFIGS = [
    {"id": 1, "name": "Ethernet Config A", "type": "ethernet"},
    {"id": 2, "name": "Fibre Channel Config B", "type": "fibre_channel"},
    {"id": 3, "name": "Ethernet Config C", "type": "ethernet"},
]

DUMMY_SCRIPTS = [
    "Array_tests", "FCScanLevelCheck", "ILO_FW_Display",
    "Reboot_Loop", "SelectiveBoot", "VMware_Advanced",
    "VMware_IO", "VMware_Perturbation", "Vol",
    "Linux_Hazard", "Linux_Perturbation",
]

DUMMY_EXECUTION_HISTORY = [
    {"log_type": "Single Script Logs", "qrf": 200, "config": 6, "script": "Array_tests", "date": "28/11/2025", "time": "22:20:10"},
    {"log_type": "Single Script Logs", "qrf": 200, "config": 6, "script": "Array_tests", "date": "18/11/2025", "time": "14:59:21"},
    {"log_type": "Single Script Logs", "qrf": 200, "config": 6, "script": "Array_tests", "date": "17/11/2025", "time": "19:45:53"},
]

DUMMY_LOG_CONTENT = """Executing Python script: C:/Users/Administrator/Desktop/HBA_Framework/priyanka/200/6/AT/main.py

QRFs and their associated config numbers as per the input file:
QRF: 200, CONFS: ['6']

PORT ENABLE/DISABLE FOR ALLETRA_6030 SAN-A

Connection established successfully!
No initiator groups found!
NO MORE OPERATIONS WILL BE RUN ON ALLETRA_6030 SAN-B.....

Waiting for 30secs...

--- TEST SUMMARY ---
ALLETRA_6030 SAN-A: NO HOSTS/PORTS
ALLETRA_6030 SAN-B: NO HOSTS/PORTS
"""


# def redirect_to_dashboard(request):
#     return redirect('dashboard')
def redirect_to_dashboard(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    else:
        return redirect('login')


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        username = request.POST.get('username', '')
        password = request.POST.get('password', '')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid username or password.')
    return render(request, 'dashboard/login.html')


def logout_view(request):
    logout(request)
    return redirect('login')


@login_required
def dashboard_view(request):
    context = {
        'total_configs': 24,
        'total_executions': 88,
        'active_users': 5,
        'recent_actions': DUMMY_RECENT_ACTIONS,
        'ethernet_configs': [c for c in DUMMY_CONFIGS if c['type'] == 'ethernet'],
        'fc_configs': [c for c in DUMMY_CONFIGS if c['type'] == 'fibre_channel'],
    }
    return render(request, 'dashboard/dashboard.html', context)


@login_required
def logs_view(request):
    # ✅ HANDLE UPLOAD
    if request.method == 'POST':
        uploaded_file = request.FILES.get('log_file')
        qrf = request.POST.get('qrf')
        config = request.POST.get('config')
        script = request.POST.get('script')

        if uploaded_file:
            content = uploaded_file.read().decode('utf-8', errors='ignore')

            LogFile.objects.create(
                qrf=qrf,
                config_number=config,
                script_name=script,
                log_file=uploaded_file,
                log_content=content,
                file_count=1
            )

        return redirect('logs')




    # ✅ FETCH REAL DATA
    logs_qs = LogFile.objects.all().order_by('-created_at')

    paginator = Paginator(logs_qs, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    logs = []
    for log in page_obj:
        logs.append({
            'id': log.id,
            'qrf': log.qrf,
            'config': log.config_number,
            'script': log.script_name,
            'count': log.file_count
        })

    return render(request, 'dashboard/logs.html', {
        'logs': logs,
        'page': page_obj.number,
        'total_pages': paginator.num_pages,
        'page_range': paginator.page_range,
    })


@login_required
def run_test_view(request):
    context = {
        'configs': DUMMY_CONFIGS,
        'scripts': DUMMY_SCRIPTS,
        'json_preview': json.dumps({
            "ILO_IP": "None",
            "ILO_USER_NAME": "None",
            "ILO_PASSWORD": "None",
            "HOST_IP": "None",
            "HOST_USER_NAME": "None",
            "HOST_PASSWORD": "None",
            "OS_TYPE": "None"
        }, indent=4),
    }
    return render(request, 'dashboard/run_test.html', context)


@login_required
def change_password_view(request):
    if request.method == 'POST':
        old_password = request.POST.get('old_password', '')
        new_password = request.POST.get('new_password', '')
        confirm_password = request.POST.get('confirm_password', '')
        if not request.user.check_password(old_password):
            messages.error(request, 'Current password is incorrect.')
        elif new_password != confirm_password:
            messages.error(request, 'New passwords do not match.')
        elif len(new_password) < 6:
            messages.error(request, 'Password must be at least 6 characters.')
        else:
            request.user.set_password(new_password)
            request.user.save()
            update_session_auth_hash(request, request.user)
            messages.success(request, 'Password changed successfully!')
            return redirect('dashboard')
    return render(request, 'dashboard/change_password.html')




from django.http import JsonResponse

def log_preview_api(request, log_id):
    try:
        log = LogFile.objects.get(id=log_id)

        print("DEBUG CONTENT:", log.log_content[:100])  # 👈 debug

        return JsonResponse({
            'content': log.log_content
        })

    except LogFile.DoesNotExist:
        return JsonResponse({'error': 'Log not found'}, status=404)
    
@login_required
def execution_history_api(request, config_id):
    return JsonResponse({
        'history': DUMMY_EXECUTION_HISTORY,
    })


from django.views.decorators.csrf import csrf_exempt
import json

@csrf_exempt
def delete_logs(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        ids = data.get('ids', [])

        LogFile.objects.filter(id__in=ids).delete()

        return JsonResponse({'success': True})