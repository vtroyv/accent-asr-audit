"""
    hand written WER metric Used to measure accuracy between the reference/real transcript 
    nd ai transcribed- I read the following to understand/implement:
        -https://elevenlabs.io/blog/word-error-rate-wer
        -https://web.stanford.edu/~jurafsky/slp3/2.pdf (section 2.9)
        
        
        returns 
        ------
        sub_count (int)
        del_count (int)
        ins_count (int)
        n_ref_words (int)
        
    
    """ 
import string
import numpy as np 


# create a translation table that removes all punctuation from the source/target texts
_TABLE = str.maketrans({c: (' ' if c == '-' else '') for c in string.punctuation})

def normalise(text: str) -> list[str]:
# lowercase, strip punctuation and collapse repeated spaces
    normalised = text.lower().translate(_TABLE).split()
    return normalised 


def wer_counts(source: str, target:str) -> tuple[int]:
    
    # delete/insert cost fixed at 1
    # substitute cost either 1 or 0 depending if same words or not
    del_cost , ins_cost = 1,1
    
    def sub_cost(i:str,j:str) -> int:
        if (i == j):
            return 0
        else:
            return 1

        
    
    # compute the wer between the source and target 
    
    # normalise 
    ref_norm = normalise(source) 
    hyp_norm = normalise(target)
    n_ref_words = len(ref_norm)
    
    ref_len = len(ref_norm) +1
    hyp_len = len(hyp_norm) +1
    
    d_matrix = np.zeros((ref_len, hyp_len),dtype=int)
    
    for i in range(1,ref_len):
        d_matrix[i,0] = d_matrix[i-1,0] + del_cost    
        
    for j in range(1,hyp_len):
        d_matrix[0,j] = d_matrix[0,j-1] + ins_cost
        
        
    # recurrence relation 
    for i in range(1, ref_len):
        for j in range(1,hyp_len):
         
            d_matrix[i,j] = min(d_matrix[i-1, j] + del_cost, 
                                d_matrix[i-1, j-1] + sub_cost(ref_norm[i-1], hyp_norm[j-1]),
                                d_matrix[i,j-1] + ins_cost)
            
            
            
    # now we begin to backtrace to count the #substitutions, deletions and insertions 
    
    del_count, sub_count, ins_count = 0,0,0
    
    i = len(ref_norm)
    j = len(hyp_norm)
    # while loop as #steps unknown in advance 
    
    while i>0 or j>0:
        # apply short-circuiting to prevent errors at edgecases e.g. when i or j =0 
        
        sub_move = i > 0 and j > 0 and d_matrix[i,j] == d_matrix[i-1,j-1] + sub_cost(ref_norm[i-1], hyp_norm[j-1])
        ins_move = j>0 and d_matrix[i,j] == d_matrix[i,j-1] + ins_cost
        del_move = i>0 and  d_matrix[i,j] == d_matrix[i-1, j] + del_cost
        
        if sub_move:
            # if sub cost is 0, sub count stays the same otherwise +=1
            sub_count += sub_cost(ref_norm[i-1], hyp_norm[j-1])
            i -= 1
            j -= 1
            continue 
        
        elif del_move:
            del_count +=1
            i -=1
            continue 
        
        elif ins_move: 
            ins_count +=1
            j -=1
            continue 
        
        else:
            raise AssertionError(f"no valid move at ({i}, {j})")
        
        
            
            
            
        
        
    
    return sub_count, del_count, ins_count, n_ref_words


if __name__ == "__main__":

    source = 'Mrs Dalloway said she would buy the flowers herself'

    target = 'Miss Dalloway said she would buy flowers herself'


    output= wer_counts(source, target)
    
    print(output)





   
    
    
    
    








