cmake_minimum_required(VERSION 3.25)
project(krunner_local VERSION 6.8.4 LANGUAGES CXX)
set(CMAKE_CXX_STANDARD 23)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_AUTOMOC ON)

find_package(Qt6 REQUIRED COMPONENTS DBus Quick Widgets)
foreach(framework Config CoreAddons Crash DBusAddons I18n KIO Runner Service WindowSystem)
    find_package(KF6${framework} REQUIRED)
endforeach()
find_package(Plasma REQUIRED)
find_package(PlasmaQuick REQUIRED)
find_package(PlasmaActivities REQUIRED)
find_package(LibKWorkspace REQUIRED)
find_package(LayerShellQt REQUIRED)

if(NOT DEFINED WORKSPACE_SOURCE)
    message(FATAL_ERROR "Use ./krunner-local build to prepare the pinned KDE sources.")
endif()
qt_add_dbus_adaptor(dbus_sources "${WORKSPACE_SOURCE}/dbus/org.kde.krunner.App.xml" view.h View)
add_executable(krunner ${dbus_sources} "${WORKSPACE_SOURCE}/main.cpp" "${WORKSPACE_SOURCE}/view.cpp")
target_include_directories(krunner PRIVATE "${WORKSPACE_SOURCE}" "${CMAKE_CURRENT_BINARY_DIR}")
target_compile_definitions(krunner PRIVATE PROJECT_VERSION="${PROJECT_VERSION}")
target_link_libraries(krunner PRIVATE
    Qt6::DBus Qt6::Quick Qt6::Widgets
    KF6::ConfigCore KF6::CoreAddons KF6::Crash KF6::DBusAddons KF6::I18n
    KF6::KIOGui KF6::Runner KF6::Service KF6::WindowSystem
    Plasma::Plasma Plasma::PlasmaQuick Plasma::Activities PW::KWorkspace LayerShellQt::Interface)
foreach(component RunCommand ResultsView ResultDelegate)
    set(file "${WORKSPACE_SOURCE}/qml/${component}.qml")
    set_source_files_properties("${file}" PROPERTIES QT_RESOURCE_ALIAS "${component}.qml")
    list(APPEND qml_files "${file}")
endforeach()
qt_add_qml_module(krunner
    URI org.kde.krunner.private.view
    RESOURCE_PREFIX /qt/qml
    VERSION 254.0
    SOURCES "${WORKSPACE_SOURCE}/view.h"
    QML_FILES ${qml_files}
)
