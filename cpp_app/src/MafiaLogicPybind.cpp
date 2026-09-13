#include <pybind11/pybind11.h>
#include <pybind11/stl.h>
#include "../include/MafiaLogic.hpp"

namespace py = pybind11;

PYBIND11_MODULE(mafia_engine, m) {
    m.doc() = "C++ игровой движок для Мафии";

    py::class_<PlayerInfo>(m, "PlayerInfo")
        .def_readonly("user_id", &PlayerInfo::user_id)
        .def_readonly("name", &PlayerInfo::name)
        .def_readonly("role", &PlayerInfo::role)
        .def_readonly("is_alive", &PlayerInfo::is_alive);

    py::class_<MafiaLogic>(m, "MafiaLogic")
        .def(py::init<>()) 
        .def("add_player", &MafiaLogic::add_player)
        .def("set_player_role", &MafiaLogic::set_player_role)
        .def("vote_mafia", &MafiaLogic::vote_mafia)
        .def("vote_doctor", &MafiaLogic::vote_doctor)
        .def("vote_day", &MafiaLogic::vote_day)
        .def("vote_sheriff", &MafiaLogic::vote_sheriff)
        .def("vote_whore", &MafiaLogic::vote_whore)
        .def("resolve_night", &MafiaLogic::resolve_night)
        .def("resolve_day_voting", &MafiaLogic::resolve_day_voting)
        .def("check_victory", &MafiaLogic::check_victory)
        .def("get_players_status", &MafiaLogic::get_players_status);
}