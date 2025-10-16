Workflow de bază

Workspace: lucrezi în ~/ros2_ws cu subfolder src/.

Build: rulat din rădăcina workspace-ului, nu din src/.

cd ~/ros2_ws
colcon build
source install/setup.bash

Dacă ai rulat din greșeală build în src/, șterge:

rm -rf ~/ros2_ws/src/build ~/ros2_ws/src/install ~/ros2_ws/src/log

Node, topic, service, interfață, parametri, launch

ROS 2 node: subprogram care face o singură treabă clară. Poți avea noduri în C++ și Python care comunică între ele.
rclcpp::spin(...) / rclpy.spin(...) ține nodul în viață până la Ctrl+C.

Executable vs. node name vs. file name:
– file name = numele fișierului tău;
– executable = cum rulezi (ros2 run pkg exec);
– node name = numele din grafic (setat în cod). Sunt diferite.

Topics: publish/subscribe (ca radio) – flux continuu, tip fix de mesaj, anonim (publisherii nu știu abonații).

Services: request/response (ca apel telefonic) – operații punctuale (calcule, setări). Client ↔ server.

Interfaces (msg/srv/action): contractul de date. Topic & service sunt „canalele”, interfața e „ce e în plic”.

Parameters: valori configurabile la runtime pentru un nod (trăiesc cât nodul). Evită hard-code.

Launch files: pornești mai multe noduri/parametri dintr-o singură comandă (nu mai dai zeci de ros2 run).

# rulează
ros2 run my_py_pkg led_panel
ros2 run my_py_pkg battery

# interfețe
ros2 interface show my_robot_interfaces/msg/HardwareStatus
ros2 interface show my_robot_interfaces/msg/LedStateArray
ros2 interface show my_robot_interfaces/srv/SetLed

# inspectare topicuri
ros2 topic echo /hardware_status
ros2 topic echo /led_panel_state
ros2 topic echo /number
ros2 topic echo /number_count

Reguli sănătoase

Nu porni 2 noduri cu același nume într-un domeniu ROS.

Declară dependențe corect:
– package.xml (depend, exec_depend etc.)
– CMakeLists.txt (C++) / setup.py (Python, console_scripts pentru executabile).

Build → Source → Run (întotdeauna în ordinea asta).

C++: std::vector<T> = vectorul din namespace std.

Funcție vs. referință la funcție: f() execută; f referință/pointer (e.g., callback).

Exemplu minimal: dependențe „mandatory” (XML & build)
package.xml (fragmente uzuale)

<buildtool_depend>ament_cmake</buildtool_depend>           <!-- C++ -->
<depend>rclcpp</depend>
<depend>std_msgs</depend>

<!-- pentru Python -->
<buildtool_depend>ament_python</buildtool_depend>
<exec_depend>rclpy</exec_depend>

<!-- interfețe custom -->
<depend>my_robot_interfaces</depend>

setup.py (fragmente Python)

data_files=[
  ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
  ('share/' + package_name, ['package.xml']),
  ('share/' + package_name + '/launch', ['launch/demo.launch.xml']),  # dacă ai launch
],
entry_points={
  'console_scripts': [
    'led_panel = my_py_pkg.led_panel:main',
    'battery = my_py_pkg.battery:main',
  ],
}
