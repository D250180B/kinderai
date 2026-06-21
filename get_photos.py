import urllib.request
import os

print("Setting up automatic test data for the teacher demo...")

# 1. Automatically create the folders
os.makedirs("Test_Known", exist_ok=True)
os.makedirs("Test_Events", exist_ok=True)
os.makedirs("Test_Output", exist_ok=True)

# 2. Bulletproof URLs from a developer testing repository (These NEVER get blocked)
student_a_url = "https://raw.githubusercontent.com/ageitgey/face_recognition/master/examples/obama.jpg"
student_b_url = "https://raw.githubusercontent.com/ageitgey/face_recognition/master/examples/biden.jpg"
group_url = "https://raw.githubusercontent.com/ageitgey/face_recognition/master/examples/two_people.jpg"

headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}

def download_image(url, filename):
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req) as response, open(filename, 'wb') as out_file:
        out_file.write(response.read())

try:
    print("Downloading photos...")
    
    # --- KNOWN FOLDER ---
    # The student we want the AI to find
    download_image(student_a_url, "Test_Known/Target_Student.jpg")

    # --- EVENTS FOLDER ---
    # Event Photo 1: MATCH (The target student is playing here)
    download_image(student_a_url, "Test_Events/Classroom_Activity_Match.jpg")
    
    # Event Photo 2: UNMATCH (A completely different student, AI should ignore this)
    download_image(student_b_url, "Test_Events/Playground_Unmatch.jpg")
    
    # Event Photo 3: MATCH (A group photo containing our target student and another student)
    download_image(group_url, "Test_Events/Group_Photo_Match.jpg")

    print("✅ SUCCESS! 4 perfect test photos are now sitting in your folders.")
    print("Go to your KinderSort GUI and hit 'Start Sorting' right now!")

except Exception as e:
    print(f"❌ Download failed: {e}")