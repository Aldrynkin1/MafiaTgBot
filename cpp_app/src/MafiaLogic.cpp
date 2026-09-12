#include "../include/MafiaLogic.hpp"
void MafiaLogic::add_player(const std::string &user_id, const std::string &name) {
    player_names[user_id] = name;
    player_alive[user_id] = true;
    player_roles[user_id] = "Innocent"; 
}

void MafiaLogic::set_player_role(const std::string &user_id, const std::string &role) {
    if (player_roles.find(user_id) != player_roles.end()) {
        player_roles[user_id] = role;
    }
}

void MafiaLogic::get_user_role(const std::string &user_id, std::string &role) {
    if (player_roles.find(user_id) != player_roles.end()) {
        role = player_roles[user_id];
    }
}

void MafiaLogic::vote_mafia(const std::string &mafia_id, const std::string &target_id) {
    if (player_alive[mafia_id] && player_roles[mafia_id] == "Mafia") {
        night_mafia_votes[mafia_id] = target_id;
    }
}

void MafiaLogic::vote_doctor(const std::string &doctor_id, const std::string &target_id) {
    if (player_alive[doctor_id] && player_roles[doctor_id] == "Doctor") {
        night_doctor_target = target_id;
    }
}

std::string MafiaLogic::vote_sheriff(const std::string &sheriff_id, const std::string &target_id, const std::string &action) {
    if (player_alive[sheriff_id] && player_roles[sheriff_id] == "Sheriff") {
        return sheriff_move(sheriff_id, target_id, action);
    }
    return "Шериф недееспособен";
}

std::string MafiaLogic::sheriff_move(const std::string &sheriff_id, const std::string &target_id, const std::string &action) {
    if (player_alive[sheriff_id] && player_roles[sheriff_id] == "Sheriff") {
        if (action == "check" && player_alive[target_id]) {
            return player_roles[target_id]; // Безопасный возврат копии строки
        } 
        if (action == "kill" && player_alive[target_id]) {
            player_alive[target_id] = false;
            return "Игрок убит шерифом";
        }
    }
    return "Действие не выполнено";
}

std::string MafiaLogic::vote_whore(const std::string &whore_id, const std::string &target_id, const std::string& username) {
    if (player_alive[whore_id] && player_roles[whore_id] == "Whore") {
        player_silenced_rounds[target_id] = 1;
        return "Игрок " + username + " был оглушен на этот раунд";
    }
    return "";
}

void MafiaLogic::vote_day(const std::string &voter_id, const std::string &target_id) {
    if (player_alive[voter_id] && player_alive[target_id]) {
        day_votes[voter_id] = target_id;
    }
}

void MafiaLogic::who_vote(const std::string &player_id, const std::string &target_id) {
    if (target_id.empty() || player_id.empty()) {
        return;
    }

    if (player_alive[player_id] && player_alive[target_id]) {
        if (player_roles[player_id] == "Mafia") {
            night_mafia_votes[player_id] = target_id;
        } 
        else {
            day_votes[player_id] = target_id;
        }
    }
}


std::string MafiaLogic::resolve_night()
{
    if (night_mafia_votes.empty())
        return "";

    std::unordered_map<std::string, int> target_counts;
    for (const auto &[mafia_id, target_id] : night_mafia_votes)
    {
        target_counts[target_id]++;
    }

    std::string final_target = "";
    int max_votes = 0;
    for (const auto &[target, count] : target_counts)
    {
        if (count > max_votes)
        {
            max_votes = count;
            final_target = target;
        }
    }

    night_mafia_votes.clear();

    if (final_target == night_doctor_target)
    {
        night_doctor_target = "";
        return "";
    }

    if (!final_target.empty())
    {
        player_alive[final_target] = false;
    }

    night_doctor_target = "";
    return final_target;
}

std::string MafiaLogic::resolve_day_voting()
{
    if (day_votes.empty())
        return "";

    std::unordered_map<std::string, int> target_counts;
    for (const auto &[voter_id, target_id] : day_votes)
    {
        target_counts[target_id]++;
    }

    std::string expelled_target = "";
    int max_votes = 0;
    for (const auto &[target, count] : target_counts)
    {
        if (count > max_votes)
        {
            max_votes = count;
            expelled_target = target;
        }
    }

    day_votes.clear();

    if (!expelled_target.empty())
    {
        player_alive[expelled_target] = false;
    }

    return expelled_target;
}

std::string MafiaLogic::check_victory()
{
    int mafia_count = 0;
    int citizens_count = 0;

    for (const auto &[user_id, alive] : player_alive)
    {
        if (alive)
        {
            if (player_roles[user_id] == "Mafia")
            {
                mafia_count++;
            }
            else
            {
                citizens_count++;
            }
        }
    }

    if (mafia_count == 0)
        return "Innocents";
    if (mafia_count >= citizens_count)
        return "Mafia";
    return "In Progress";
}

std::vector<PlayerInfo> MafiaLogic::get_players_status()
{
    std::vector<PlayerInfo> status;
    for (const auto &[user_id, name] : player_names)
    {
        status.push_back({user_id,
                          name,
                          player_roles[user_id],
                          player_alive[user_id]});
    }
    return status;
}