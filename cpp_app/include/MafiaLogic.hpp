#pragma once
#include <string>
#include <vector>
#include <unordered_map>
#include <algorithm>

enum class GamePhase
{
    Waiting,
    DayDiscuss,
    DayVoting,
    Night,
};

struct PlayerInfo
{
    std::string user_id;
    std::string name;
    std::string role;
    bool is_alive;
};

class MafiaLogic
{
private:
    GamePhase current_phase;
    std::unordered_map<std::string, std::string> player_names;
    std::unordered_map<std::string, std::string> player_roles;
    std::unordered_map<std::string, bool> player_alive;
    std::unordered_map<std::string, std::string> night_mafia_votes;
    std::string night_doctor_target;
    std::unordered_map<std::string, std::string> day_votes;
    std::unordered_map<std::string, int> player_silenced_rounds;

public:
    MafiaLogic() : current_phase(GamePhase::Waiting), night_doctor_target("") {}
    ~MafiaLogic() = default;
    void add_player(const std::string &user_id, const std::string &name);
    void set_player_role(const std::string &user_id, const std::string &role);
    void vote_mafia(const std::string &mafia_user_id, const std::string &target_user_id);
    void vote_doctor(const std::string &doctor_user_id, const std::string &target_user_id);
    void vote_day(const std::string &voter_id, const std::string &target_user_id);
    void get_user_role(const std::string &user_id, std::string &role);
    std::string vote_sheriff(const std::string &sheriff_id, const std::string &target_id, const std::string &action);
    std::string vote_whore(const std::string &whore_id, const std::string &target_id, const std::string &username);
    std::string sheriff_move(const std::string &sheriff_id, const std::string &target_id, const std::string &action);
    void who_vote(const std::string &player_id, const std::string &target_id);
    std::string resolve_night();
    std::string resolve_day_voting();
    std::string check_victory();
    std::vector<PlayerInfo> get_players_status();
};