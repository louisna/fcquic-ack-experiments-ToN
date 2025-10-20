import os
import pandas as pd


def read_dir(root):
    """
    Returns a list of all the CSV files.
    """
    data = list()

    for d in os.listdir(root):
        this_dir = list()
        # Only get flexicast.
        if not d.startswith("res-False"): continue

        # Get the infos.
        tab = d.split("-")
        if tab[1] == "False":
            unicast = False
        else:
            unicast = True
        size = int(tab[2])
        nb_recv = int(tab[3])
        timer = int(tab[4])

        for filename in os.listdir(os.path.join(root, d)):
            if not filename[-4:] == ".csv": continue
            if filename.startswith("server-"): continue
            this_dir.append(os.path.join(root, d, filename))
        
        data.append((unicast, size, nb_recv, timer, this_dir))
    
    return data


# Get the number of similar losses here.
# First, need to filter the packet numbers of the unicast path.
def get_correlation(data):
    for unicast, size, nb_recv, timer, files in data:
        recv_pn_list = list()
        if nb_recv == 1: continue
        if not (nb_recv == 4 and timer == 0): continue
        for filepath in files:
            df = pd.read_csv(filepath)
            print(filepath)

            # Try to filter out the packet numbers from the unicast path.
            # We do this by removing entries where the difference with the number just before is huge.
            pn_list = list(df["packet_number"])
            filtered_pn = list()
            current_max = 0
            for pn in pn_list:
                if pn + 300 < current_max: continue
                filtered_pn.append(pn)
                current_max = max(current_max, pn)

            recv_pn_list.append(set(filtered_pn))
    
        # Compute the missing packet_numbers.
        missing_pn_list = list()
        for i_recv, recv_pn in enumerate(recv_pn_list):
            missing_pn = set()
            max_pn = max(recv_pn)
            for i in range(max_pn + 1):
                if i not in recv_pn:
                    missing_pn.add(i)
            
            missing_pn_list.append(missing_pn)

            if i_recv == 2:
                print(missing_pn_list[2], max_pn)
        
        # Finally, compute the intersection.
        total_lost = list()
        intersection = missing_pn_list[0].intersection(*missing_pn_list[1:])
        for missing_pn in missing_pn_list:
            total_lost.append(len(missing_pn))
        for i in range(len(missing_pn_list) - 1):
            for j in range(1, len(missing_pn_list)):
                if i == j: continue
                print(len(missing_pn_list[i].intersection(missing_pn_list[j])), end=" ")
        print(f"\n For stats Flexicast: {not unicast}; size: {size}; nb_recv: {nb_recv}; timer: {timer}. Losses per receiver: {total_lost}. Total losses: {sum(total_lost)}. Intersection: {len(intersection)}")


if __name__ == "__main__":
    data = read_dir(".")
    get_correlation(data)